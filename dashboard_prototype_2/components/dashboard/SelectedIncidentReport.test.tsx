import { describe, expect, it } from 'vitest'
import { fireEvent, render, screen } from '@testing-library/react'
import SelectedIncidentReport, { STATEWIDE } from './SelectedIncidentReport'
import type { Incident } from '@/lib/types'

const incident = (id: number, district: string | undefined, event: string) =>
  ({
    id, state: 'Jammu and Kashmir', district, place: district ?? 'Jammu and Kashmir', event, severity: 'high',
    time: '2026-12-29T12:48:00Z', source: 'pipeline+official', confidence: 93, reports: 22,
    consensus: 'Low', independentSources: 1, value: undefined,
  }) as unknown as Incident

const filters = { state: 'all', district: 'all', eventType: 'all', severity: 'all' }

describe('SelectedIncidentReport drill-down', () => {
  it('opens incidents that cover a whole state (no district)', () => {
    const incidents = [incident(1, undefined, 'Avalanche'), incident(2, 'Srinagar', 'Heavy Snowfall')]
    render(<SelectedIncidentReport incident={null} filteredIncidents={incidents} filters={filters}
                                   navKey={0} onClose={() => {}} onSelect={() => {}} />)
    fireEvent.click(screen.getByText('Jammu and Kashmir'))
    fireEvent.click(screen.getByText(STATEWIDE))
    expect(screen.getByText('Avalanche')).toBeTruthy()
    expect(screen.queryByText('Heavy Snowfall')).toBeNull()
    expect(screen.getByText("Jammu and Kashmir (state-wide)")).toBeTruthy()
  })
})
