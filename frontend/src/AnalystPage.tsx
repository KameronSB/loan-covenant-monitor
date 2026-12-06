import { useState } from 'react'
import { useApi, type SnapshotResponse } from './analystApi'

const labels = {
  within_limit: 'Within limit',
  above_limit: 'Above limit',
  needs_review: 'Needs review',
}

function multiple(value: string, signed = false) {
  const [whole, fraction = ''] = value.split('.')
  const digits = /e/i.test(value) ? value : `${whole}.${fraction.padEnd(2, '0')}`
  const zero = /^-?0(?:\.0+)?(?:e[+-]?\d+)?$/i.test(value)

  if (zero) return '0.00×'
  if (digits.startsWith('-')) return `−${digits.slice(1)}×`
  return `${signed ? '+' : ''}${digits}×`
}

function Field({ label, value }: { label: string; value: string }) {
  return (
    <div className="border-t py-3">
      <dt className="text-sm text-muted-foreground">{label}</dt>
      <dd className="mt-1 font-medium tabular-nums">{value}</dd>
    </div>
  )
}

function RequestError({ message, retry }: { message: string; retry: () => void }) {
  return (
    <div className="my-4">
      <p role="alert" className="error">{message}</p>
      <button type="button" className="cursor-pointer underline" onClick={retry}>
        Retry
      </button>
    </div>
  )
}

function QuarterDetails({ quarter }: { quarter: string }) {
  const query = new URLSearchParams({ quarter })
  const { state, retry } = useApi<SnapshotResponse>(`/api/snapshots?${query}`)

  if (state.kind === 'loading') {
    return <p role="status">Loading assessment…</p>
  }

  if (state.kind === 'error') {
    return <RequestError message={state.message} retry={retry} />
  }

  const { assessment, source_title, source_url, section } = state.data
  const { snapshot, calculation, base_rule, status, reason } = assessment

  return (
    <article className="mt-6 space-y-8">
      <header>
        <h2>{snapshot.borrower}</h2>
        <p className="mt-2">
          <strong>{labels[status]}</strong> · {snapshot.quarter_end}
        </p>
        <p className="mt-1">{reason}</p>
      </header>

      <dl className="grid gap-x-6 sm:grid-cols-3">
        <Field
          label="Borrower leverage"
          value={calculation ? multiple(calculation.ratio) : '—'}
        />
        {calculation ? (
          <Field label="Applicable maximum" value={multiple(calculation.maximum)} />
        ) : (
          <Field label="Base maximum" value={base_rule ? multiple(base_rule.maximum) : '—'} />
        )}
        <Field
          label="Signed headroom"
          value={calculation ? multiple(calculation.headroom, true) : '—'}
        />
      </dl>

      <section>
        <h2>Financial inputs</h2>
        <p className="my-2 text-sm">USD millions · synthetic borrower data</p>
        <dl className="grid gap-x-6 sm:grid-cols-3">
          <Field label="Debt" value={snapshot.debt_usd_m ?? 'Missing'} />
          <Field label="Eligible cash" value={snapshot.eligible_cash_usd_m ?? 'Missing'} />
          <Field label="TTM adjusted EBITDA" value={snapshot.ttm_adjusted_ebitda_usd_m ?? 'Missing'} />
          <Field label="Acquisition election" value={snapshot.acquisition_election} />
          <Field label="Referenced evidence ID" value={snapshot.evidence_id ?? 'Missing'} />
        </dl>
      </section>

      <section>
        <h2>Source clause</h2>
        <p className="mt-2"><a href={source_url}>{source_title}</a></p>
        <p>{section} · {base_rule?.locator ?? 'Clause unavailable'}</p>
        {base_rule && <p className="text-sm">Cited text: “{base_rule.source_phrase}”</p>}
      </section>
    </article>
  )
}

export default function AnalystPage() {
  const { state, retry } = useApi<string[]>('/api/quarters')
  const [selection, setSelection] = useState('')
  const quarters = state.kind === 'ready' ? state.data : []
  const quarter = selection || quarters[0]

  return (
    <main className="sheet">
      <h1>Quarterly assessment</h1>

      {state.kind === 'loading' && (
        <p role="status" className="mt-6">Loading quarters…</p>
      )}

      {state.kind === 'error' && (
        <RequestError message={state.message} retry={retry} />
      )}

      {state.kind === 'ready' && quarters.length === 0 && (
        <p className="mt-6">No quarters available.</p>
      )}

      {quarter && (
        <>
          <label className="mt-6 block font-medium" htmlFor="quarter">
            Fiscal quarter end
          </label>
          <select
            id="quarter"
            className="my-2 rounded border bg-background px-3 py-2"
            value={quarter}
            onChange={event => setSelection(event.target.value)}
          >
            {quarters.map(day => <option key={day} value={day}>{day}</option>)}
          </select>

          <QuarterDetails key={quarter} quarter={quarter} />
        </>
      )}
    </main>
  )
}