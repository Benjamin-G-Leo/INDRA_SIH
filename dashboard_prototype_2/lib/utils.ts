import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

const OFFICIAL_SOURCES: Record<string, string> = { imd_api: 'IMD', sachet: 'SACHET', usgs: 'USGS', official: 'OFFICIAL' }

/** Short name of the official source behind an incident ('IMD', 'SACHET', 'USGS', 'OFFICIAL'), or null. */
export function officialIssuer(source: string): string | null {
  return OFFICIAL_SOURCES[source] ?? (source.endsWith('_imd') ? 'IMD' : null)
}

/** True for incidents built only from official records - IMD, NDMA SACHET or USGS - with no public reports,
 *  so they have no AI confidence score. */
export function isImdOnly(source: string, reports: number, confidence: number): boolean {
  return confidence === 0 && reports > 0 && officialIssuer(source) !== null
}

export type FreshnessState = 'fresh' | 'stale' | 'updating' | 'sample'

export function formatIST(date: Date): string {
  const formatter = new Intl.DateTimeFormat('en-IN', {
    timeZone: 'Asia/Kolkata',
    day: '2-digit',
    month: 'short',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    hour12: false,
  })
  return formatter.format(date).toUpperCase() + ' IST'
}

/** Data is "fresh" only if the IMD data behind it was observed recently - not merely because the file was re-read. */
export const DATA_STALE_AFTER_MS = 3 * 60 * 60 * 1000

export function computeDataFreshness(
  dataAsOf: string | null,
  isSample: boolean,
  syncing: boolean,
  nowMs: number = Date.now(),
  staleAfterMs: number = DATA_STALE_AFTER_MS,
): FreshnessState {
  if (syncing) return 'updating'
  if (isSample) return 'sample'
  const t = dataAsOf ? Date.parse(dataAsOf) : NaN
  if (Number.isNaN(t)) return 'stale'
  return nowMs - t > staleAfterMs ? 'stale' : 'fresh'
}

export function freshnessLabel(state: FreshnessState): string {
  return { fresh: 'FRESH', stale: 'STALE DATA', updating: 'UPDATING', sample: 'SAMPLE DATA' }[state]
}

export function computeFreshness(
  lastSync: Date | null | undefined,
  syncing: boolean,
  staleThresholdMs: number = 60_000,
): FreshnessState {
  if (syncing || !lastSync) return 'updating'
  const ageMs = Date.now() - lastSync.getTime()
  return ageMs > staleThresholdMs ? 'stale' : 'fresh'
}

/** ISO timestamp -> "09 JAN 2025, 13:26 IST". Anything that is not a parseable date is returned unchanged. */
export function formatTimestamp(value: string): string {
  const date = new Date(value)
  if (Number.isNaN(date.getTime()) || !/^\d{4}-\d{2}-\d{2}/.test(value)) return value
  const text = new Intl.DateTimeFormat('en-IN', {
    timeZone: 'Asia/Kolkata', day: '2-digit', month: 'short', year: 'numeric', hour: '2-digit', minute: '2-digit', hour12: false,
  }).format(date)
  return text.toUpperCase() + ' IST'
}
