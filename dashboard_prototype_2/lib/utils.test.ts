import { describe, expect, it } from 'vitest'
import { computeDataFreshness, computeFreshness, formatTimestamp, isImdOnly, officialIssuer } from '@/lib/utils'

describe('computeFreshness', () => {
  it('returns updating when syncing is true', () => {
    expect(computeFreshness(new Date(), true)).toBe('updating')
  })

  it('returns updating when lastSync is null', () => {
    expect(computeFreshness(null, false)).toBe('updating')
  })

  it('returns updating when lastSync is undefined', () => {
    expect(computeFreshness(undefined, false)).toBe('updating')
  })

  it('returns fresh when sync happened recently', () => {
    const now = new Date()
    expect(computeFreshness(now, false)).toBe('fresh')
  })

  it('returns stale when sync is older than threshold', () => {
    const oldDate = new Date(Date.now() - 120_000) // 2 minutes ago
    expect(computeFreshness(oldDate, false, 60_000)).toBe('stale')
  })

  it('uses custom stale threshold', () => {
    const recentDate = new Date(Date.now() - 30_000) // 30 seconds ago
    expect(computeFreshness(recentDate, false, 10_000)).toBe('stale')
    expect(computeFreshness(recentDate, false, 60_000)).toBe('fresh')
  })
})
describe('formatTimestamp', () => {
  it('formats an ISO timestamp in IST', () => {
    expect(formatTimestamp('2025-01-09T07:56:17Z')).toContain('IST')
    expect(formatTimestamp('2025-01-09T07:56:17Z')).toContain('13:26')
  })

  it('leaves non-date text unchanged', () => {
    expect(formatTimestamp('SYNTHETIC')).toBe('SYNTHETIC')
    expect(formatTimestamp('41 min ago')).toBe('41 min ago')
  })
})

describe('computeDataFreshness', () => {
  const now = Date.parse('2026-12-24T13:00:00Z')
  it('is fresh when IMD data was observed within 3 hours', () => {
    expect(computeDataFreshness('2026-12-24T12:27:44Z', false, false, now)).toBe('fresh')
  })
  it('is stale when the data is old, however recently the file was re-read', () => {
    expect(computeDataFreshness('2026-12-24T08:00:00Z', false, false, now)).toBe('stale')
    expect(computeDataFreshness('2025-09-10T00:45:00Z', false, false, now)).toBe('stale')
    expect(computeDataFreshness(null, false, false, now)).toBe('stale')
  })
  it('labels generated data as sample, never as live', () => {
    expect(computeDataFreshness('2026-12-24T12:59:00Z', true, false, now)).toBe('sample')
  })
  it('shows updating while a refresh runs', () => {
    expect(computeDataFreshness('2026-12-24T12:59:00Z', false, true, now)).toBe('updating')
  })
})

describe('official sources', () => {
  it('names the issuer of official-only incidents', () => {
    expect(officialIssuer('imd_api')).toBe('IMD')
    expect(officialIssuer('sachet')).toBe('SACHET')
    expect(officialIssuer('usgs')).toBe('USGS')
    expect(officialIssuer('official')).toBe('OFFICIAL')
    expect(officialIssuer('pipeline_imd')).toBe('IMD')
    expect(officialIssuer('pipeline')).toBeNull()
    expect(officialIssuer('pipeline+official')).toBeNull()
  })

  it('treats SACHET and USGS incidents without public reports as official-only', () => {
    expect(isImdOnly('sachet', 1, 0)).toBe(true)
    expect(isImdOnly('usgs', 2, 0)).toBe(true)
    expect(isImdOnly('pipeline+official', 5, 80)).toBe(false)
    expect(isImdOnly('pipeline', 3, 0)).toBe(false)
  })
})
