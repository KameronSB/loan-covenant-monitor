import { Link } from 'react-router'
import './App.css'

export default function App() {
  return (
    <main className="sheet">
      <div className="case-intro">
        <section>
          <p className="folio">Borrower file / Jan–Apr 2025</p>
          <h1>Alder Ridge<br /><i>Components</i></h1>
          <p className="lede">In January, 4.50× was inside the covenant. By April, the same leverage was above the limit. The change was in the agreement.</p>
        </section>
        <figure className="plot">
          <figcaption>Net leverage <span>multiple of EBITDA</span></figcaption>
          <svg viewBox="0 0 360 168" role="img" aria-label="Agreement maximum falls from 4.75 times in January to 4.25 times in April. Borrower leverage remains at 4.50 times.">
            <path className="gridlines" d="M52 32H344 M52 76H344 M52 120H344 M62 18V131 M333 18V131" />
            <g fill="currentColor" fontSize="13">
              <text x="0" y="36">4.75×</text><text x="0" y="80">4.50×</text><text x="0" y="124">4.25×</text>
              <text x="52" y="154">03 Jan</text><text x="344" y="154" textAnchor="end">04 Apr</text>
            </g>
            <path className="limit-line" d="M62 32H333V120" />
            <circle cx="62" cy="32" r="4" className="limit-dot" /><circle cx="333" cy="120" r="4" className="limit-dot" />
            <path className="borrower-line" d="M62 76H333" />
          </svg>
          <div className="plot-key"><span>Agreement maximum</span><span>Borrower leverage</span></div>
        </figure>
      </div>
      <section className="comparison">
        <div>
          <h2>Quarterly comparison</h2>
          <table>
            <caption className="sr-only">Covenant assessment at each quarter end</caption>
            <thead><tr><th scope="col">Quarter end</th><th scope="col">3 Jan 2025</th><th scope="col">4 Apr 2025</th></tr></thead>
            <tbody>
              <tr><th scope="row">Borrower leverage</th><td>4.50×</td><td>4.50×</td></tr>
              <tr><th scope="row">Maximum</th><td>4.75×</td><td>4.25×</td></tr>
              <tr className="balance"><th scope="row">Headroom</th><td>+0.25×</td><td>−0.25×</td></tr>
              <tr><th scope="row">Assessment</th><td>Within limit</td><td>Above limit</td></tr>
              <tr><th scope="row">Clause</th><td>§7.01(iii)</td><td>§7.01(iv)</td></tr>
            </tbody>
          </table>
        </div>
        <aside className="margin-note">
          <h2>Calculation note</h2>
          <p>For both quarters, subtract $60m of eligible cash from $510m of debt. Divide the remaining $450m by $100m of trailing adjusted EBITDA.</p>
          <p className="equation">$450m ÷ $100m = 4.50×</p>
          <Link to="/ask">How is headroom measured?</Link>
        </aside>
      </section>
      <p className="citation">Alder Ridge is fictional. The covenant schedule comes from the <a href="https://www.sec.gov/Archives/edgar/data/1424929/000142492924000128/foxf2024-09x2710xqex101.htm">Fox Factory Third Amendment, §2</a> (31 July 2024).</p>
    </main>
  )
}
