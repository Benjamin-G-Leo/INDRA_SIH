/* ===== Data-access boundary for INDRA prototype dataset =====

This module provides:
1. An asynchronous-capable data-source interface (IncidentDataSource)
2. A static implementation that loads the prototype JSON fixture
3. A deterministic, collision-checked mapping from canonical string IDs
   to the dashboard's existing numeric Incident.id / Alert.incidentId
4. An adapter from CanonicalIncident / CanonicalAlert to the existing
   dashboard Incident / Alert interfaces

Existing dashboard types (Incident, Alert, Severity, LifecycleStage) are
NOT modified. This module is additive.

Every record states whether it is synthetic. The adapter uses supplied
canonical values wherever available. Where the existing dashboard type
requires a field that the canonical dataset does not provide, the
fallback is documented as a prototype-only limitation — it is NOT
inferred from public urgency, IMD alert colour, or any analytical
derivation, and it is NOT presented as a verified finding.
*/

import type {
  CanonicalAlert,
  CanonicalIncident,
  PrototypeDataset,
  Severity,
} from './types'
import type { Alert, Incident } from './types'

/** Checks a dataset against the schema contract. Throws on the first problem. */
export function validateDataset(dataset: PrototypeDataset): void {
  if (dataset.schemaVersion !== '1.0.0') {
    throw new Error(`Unsupported schema version: ${dataset.schemaVersion}`)
  }

  const incidentIds = dataset.incidents.map(i => i.incidentId)
  if (new Set(incidentIds).size !== incidentIds.length) {
    throw new Error('Duplicate incidentId in dataset')
  }

  const validIncidentIds = new Set(incidentIds)
  for (const alert of dataset.alerts) {
    if (!validIncidentIds.has(alert.incidentId)) {
      throw new Error(
        `Alert ${alert.alertId} references unknown incidentId ${alert.incidentId}`
      )
    }
  }

  // Every record must say whether it is synthetic; live IMD data is allowed and marked isSynthetic: false.
  for (const inc of dataset.incidents) {
    if (typeof inc.isSynthetic !== 'boolean') {
      throw new Error(`Incident ${inc.incidentId} does not state isSynthetic`)
    }
  }
  for (const alert of dataset.alerts) {
    if (typeof alert.isSynthetic !== 'boolean') {
      throw new Error(`Alert ${alert.alertId} does not state isSynthetic`)
    }
  }
  for (const rec of dataset.sourceRecords) {
    const id = rec.kind === 'public' ? rec.sourceRecordId : rec.recordId
    if (typeof rec.isSynthetic !== 'boolean') {
      throw new Error(`Source record ${id} does not state isSynthetic`)
    }
  }
}

/* ------------------------------------------------------------------ */
/*  Remote implementation: the JSON written by the pipeline           */
/*  (weather_platform_v2/export_dashboard.py)                         */
/* ------------------------------------------------------------------ */

export const DEFAULT_DATASET_URL = process.env.NEXT_PUBLIC_DATASET_URL ?? '/data/indra-dataset.json'

/** Fetches and validates the pipeline dataset. Never falls back to other data: errors are thrown to the caller. */
export async function loadRemoteDataset(url: string = DEFAULT_DATASET_URL): Promise<PrototypeDataset> {
  const res = await fetch(url, { cache: 'no-store' })
  if (!res.ok) {
    throw new Error(`Could not load ${url} (HTTP ${res.status}). Run export_dashboard.py in weather_platform_v2 to create it.`)
  }
  const dataset = (await res.json()) as PrototypeDataset
  validateDataset(dataset)
  return dataset
}

/* ------------------------------------------------------------------ */
/*  Canonical-to-dashboard adapter                                    */
/* ------------------------------------------------------------------ */

/**
 * Adapts a CanonicalIncident to the existing dashboard Incident type.
 *
 * Supplied canonical values are preserved wherever available.
 * Required dashboard fields that the canonical dataset does not provide
 * receive documented prototype-only fallbacks. These fallbacks are
 * NOT inferred from public urgency, IMD alert colour, or any analytical
 * derivation, and they are NOT presented as verified findings.
 *
 * Limitations:
 *   - consensus / independentSources: measured from the number of distinct
 *     public platforms among the incident's supporting reports, when the
 *     caller passes it (3+ platforms High, 2 Medium, otherwise Low). Without
 *     that count they are 'Low' / '0 platforms', never an invented 'Medium'.
 *   - confidence: optional in canonical dataset. Fallback 0 is a
 *     prototype-only placeholder.
 *   - severity: optional in canonical dataset. Fallback 'low' is a
 *     prototype-only placeholder. NOT mapped from urgency/IMD colour.
 *   - status: optional in canonical dataset. Fallback 'Detected' is a
 *     prototype-only fallback.
 */
export function adaptIncidentToDashboard(
  c: CanonicalIncident,
  idMap: Map<string, number>,
  platforms: number = 0
): Incident {
  const numericId = idMap.get(c.incidentId)
  if (numericId === undefined) {
    throw new Error(`No numeric ID mapped for canonical incident "${c.incidentId}"`)
  }

  return {
    id: numericId,
    event: c.eventType,
    name: c.eventType,
    place: c.place,
    state: c.state,
    district: c.district ?? '',
    severity: c.severity ?? 'low',
    value: c.value ?? '',
    source: c.dataSource,
    reports: c.sourceCount,
    confidence: c.confidence ?? 0,
    consensus: platforms >= 3 ? 'High' : platforms === 2 ? 'Medium' : 'Low',
    independentSources: `${platforms} platform${platforms === 1 ? '' : 's'}`,
    status: c.status ?? 'Detected',
    impact: '',
    lat: c.latitude,
    lng: c.longitude,
    time: c.updatedAt,
    alertText: '',
    areaAffected: {
      area: '',
      population: '',
      hospitals: '',
      schools: '',
      roads: '',
      infrastructure: '',
      districts: '',
    },
    evidence: [],
  }
}

/**
 * Adapts a CanonicalAlert to the existing dashboard Alert type.
 *
 * Same principles: supplied values preserved, documented fallbacks only
 * where the existing type requires a field the canonical dataset lacks.
 */
export function adaptAlertToDashboard(
  a: CanonicalAlert,
  idMap: Map<string, number>
): Alert {
  const numericIncidentId = idMap.get(a.incidentId)
  if (numericIncidentId === undefined) {
    throw new Error(
      `Alert ${a.alertId} references unmapped incidentId "${a.incidentId}"`
    )
  }

  return {
    sev: a.severity ?? 'low',
    event: a.eventType,
    place: a.place,
    time: a.time,
    text: a.text,
    confidence: a.confidence ?? '',
    source: a.source,
    incidentId: numericIncidentId,
    status: a.status ?? 'Detected',
  }
}