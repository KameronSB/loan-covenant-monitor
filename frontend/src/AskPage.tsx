import { Link } from 'react-router'

export default function AskPage() {
  return (
    <main className="sheet reading-page">
      <p className="folio">Alder Ridge / Reading notes</p>
      <h1>Ask about <i>the case.</i></h1>
      <div className="questions">
        <details open>
          <summary>How is headroom measured?</summary>
          <p>Subtract borrower leverage from the agreement maximum. In January, 4.75× minus 4.50× left 0.25× of room. In April, 4.25× minus 4.50× gave −0.25×. The negative sign means the borrower exceeded the maximum.</p>
        </details>
        <details>
          <summary>Why did the maximum fall in April?</summary>
          <p>The amendment sets a different maximum for each quarter end. January falls under §7.01(iii) and April under §7.01(iv). Alder Ridge’s acquisition election was inactive in both quarters, so the base limits apply.</p>
        </details>
        <details>
          <summary>Which parts of the case are real?</summary>
          <p>The limits and dates come from Fox Factory’s published credit amendment. Alder Ridge Components and its financial records were created for this example.</p>
        </details>
      </div>
      <Link to="/" className="return-link">← Back to the quarterly comparison</Link>
    </main>
  )
}
