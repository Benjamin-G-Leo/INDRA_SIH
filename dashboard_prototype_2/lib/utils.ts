import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

/** True for incidents built only from an official IMD warning (no public reports, so no AI confidence score). */
export function isImdOnly(source: string, reports: number, confidence: number): boolean {
  return confidence === 0 && reports > 0 && (source === 'imd_api' || source.endsWith('_imd'))
}

export type FreshnessState = 'fresh' | 'stale' | 'updating'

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
