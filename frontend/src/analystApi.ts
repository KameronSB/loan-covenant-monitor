import { useEffect, useState } from 'react'

export type SnapshotResponse = {
  assessment: {
    status: 'within_limit' | 'above_limit' | 'needs_review'
    reason: string
    snapshot: {
      borrower: string
      quarter_end: string
      debt_usd_m: string | null
      eligible_cash_usd_m: string | null
      ttm_adjusted_ebitda_usd_m: string | null
      acquisition_election: 'inactive' | 'active' | 'unknown'
      evidence_id: string | null
    }
    base_rule: {
      maximum: string
      locator: string
      source_phrase: string
    } | null
    calculation: {
      ratio: string
      maximum: string
      headroom: string
    } | null
  }
  source_title: string
  source_url: string
  section: string
}

type LoadState<T> =
  | { kind: 'loading' }
  | { kind: 'ready'; data: T }
  | { kind: 'error'; message: string }

export function useApi<T>(path: string) {
  const [state, setState] = useState<LoadState<T>>({ kind: 'loading' })
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    const controller = new AbortController()

    async function load() {
      try {
        const response = await fetch(path, { signal: controller.signal })

        if (!response.ok) {
          throw new Error(`The API returned HTTP ${response.status}.`)
        }

        const data: T = await response.json()

        if (!controller.signal.aborted) {
          setState({ kind: 'ready', data })
        }
      } catch (error) {
        if (!controller.signal.aborted) {
          const message = error instanceof Error ? error.message : 'Request failed.'
          setState({ kind: 'error', message })
        }
      }
    }

    void load()
    return () => controller.abort()
  }, [path, attempt])

  function retry() {
    setState({ kind: 'loading' })
    setAttempt(previous => previous + 1)
  }

  return { state, retry }
}