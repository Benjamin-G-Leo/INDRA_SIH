'use client'

import { createContext, useCallback, useContext, useEffect, useRef, useState } from 'react'
import { useFilters, type FilterState } from './FilterToolbar'
import type { CanonicalIncident, SourceRecord, PublicReport } from '@/lib/types'
import { adaptIncidentToDashboard, adaptAlertToDashboard, loadRemoteDataset } from '@/lib/data-source'
import type { Incident, Alert } from '@/lib/types'

type FilterContextValue = {
  filters: FilterState
  setFilter: (key: keyof FilterState, value: string) => void
  reset: () => void
  filteredIncidents: Incident[]
  filteredAlerts: Alert[]
  filteredReports: PublicReport[]
  loading: boolean
  error: Error | null
  /** Dataset timestamp written by the pipeline (ISO), once loaded. */
  generatedAt: string | null
  /** When the data behind the dashboard was observed (ISO); null if unknown. */
  dataAsOf: string | null
  /** True when every incident is generated sample data, so the dashboard must not present it as live. */
  isSample: boolean
  /** Newest public-report timestamp in the whole dataset (ISO). The analysis charts end here, not at the wall clock. */
  latestReportAt: string | null
  /** Re-reads the dataset file without showing the loading screen. Resolves when done. */
  refresh: () => Promise<void>
}

const FilterContext = createContext<FilterContextValue | null>(null)
const NO_INCIDENTS: Incident[] = []

export function FilterProvider({ children }: { children: React.ReactNode }) {
  const [data, setData] = useState<{ incidents: Incident[]; alerts: Alert[]; sourceRecords: SourceRecord[] } | null>(null)
  // One filter implementation for the whole app: the tested useFilters hook from FilterToolbar.
  const { filters, setFilter, reset, filteredIncidents } = useFilters(data ? data.incidents : NO_INCIDENTS)
  const [generatedAt, setGeneratedAt] = useState<string | null>(null)
  const [dataAsOf, setDataAsOf] = useState<string | null>(null)
  const [isSample, setIsSample] = useState(false)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<Error | null>(null)

  const hasData = useRef(false)

  const load = useCallback(async () => {
    try {
      const dataset = await loadRemoteDataset()
      const idMap = buildIdMap(dataset.incidents)
      const platformOf = new Map<string, string>()
      for (const r of dataset.sourceRecords) if (r.kind === 'public') platformOf.set(r.sourceRecordId, r.source)
      setData({
        incidents: dataset.incidents.map(inc =>
          adaptIncidentToDashboard(inc, idMap, new Set(inc.supportingSourceIds.map(id => platformOf.get(id)).filter(Boolean)).size)),
        alerts: dataset.alerts.map(alert => adaptAlertToDashboard(alert, idMap)),
        sourceRecords: dataset.sourceRecords,
      })
      setGeneratedAt(dataset.generatedAt)
      const newest = dataset.incidents.reduce<string | null>((m, i) => (m === null || i.updatedAt > m ? i.updatedAt : m), null)
      setDataAsOf(dataset.dataAsOf ?? newest)
      setIsSample(dataset.incidents.length > 0 && dataset.incidents.every(i => i.isSynthetic))
      hasData.current = true
      setError(null)
    } catch (err) {
      // A failed background refresh keeps the data already on screen; only a failed first load is an error state.
      if (!hasData.current) setError(err instanceof Error ? err : new Error(String(err)))
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => { void load() }, [load])

  const visibleIds = new Set(filteredIncidents.map(i => i.id))
  const filteredAlerts = data ? data.alerts.filter(alert => visibleIds.has(alert.incidentId)) : []

  const filteredReports = data
    ? data.sourceRecords
        .filter((r): r is PublicReport =>
          r.kind === 'public' && typeof r.postedAt === 'string'
        )
        .filter(r => {
          if (filters.state !== 'all' && r.state.toUpperCase() !== filters.state.toUpperCase()) return false
          if (filters.district !== 'all' && r.locality?.toUpperCase() !== filters.district.toUpperCase()) return false
          return true
        })
    : []

  const latestReportAt = data
    ? data.sourceRecords.reduce<string | null>((m, r) => (r.kind === 'public' && (m === null || r.postedAt > m) ? r.postedAt : m), null)
    : null

  return (
    <FilterContext.Provider
      value={{
        filters,
        setFilter,
        reset,
        filteredIncidents,
        filteredAlerts,
        filteredReports,
        loading,
        error,
        generatedAt,
        dataAsOf,
        isSample,
        latestReportAt,
        refresh: load,
      }}
    >
      {children}
    </FilterContext.Provider>
  )
}

function buildIdMap(incidents: CanonicalIncident[]): Map<string, number> {
  const map = new Map<string, number>()
  let nextId = 1
  const sorted = [...incidents].sort((a, b) => a.incidentId.localeCompare(b.incidentId))
  for (const inc of sorted) {
    map.set(inc.incidentId, nextId++)
  }
  return map
}

export function useSharedFilters() {
  const ctx = useContext(FilterContext)
  if (!ctx) {
    throw new Error('useSharedFilters must be used within FilterProvider')
  }
  return ctx
}