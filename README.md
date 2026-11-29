Loan Covenant Monitor
Alder Ridge Components reports the same leverage ratio in two consecutive quarters. In January it is within its loan covenant. In April it is above the limit. The borrower's finances stayed the same, but the agreement lowered the maximum.

Loan Covenant Monitor is a fintech portfolio project built around that case. The goal is to let a credit analyst select a fiscal quarter, see how much headroom the borrower has, and trace the assessment to the financial inputs and the clause that sets the limit.

Current status. The repository contains the example dataset, a Python 3.12 project managed with uv, and a working React and TypeScript starter built with Vite. Running it today opens the Vite starter screen. The first implementation milestone is the covenant calculation and analyst view.
The two-quarter example
Alder Ridge is fictional. In both quarters it has $510m of debt, $60m of eligible cash and $100m of trailing twelve-month adjusted EBITDA. Its acquisition election is inactive. The simplified demo ratio is (510 − 60) / 100 = 4.50×. Signed headroom is the applicable maximum minus the borrower ratio.
Fiscal quarter end	Borrower ratio	Base maximum	Signed headroom	Expected assessment	Source clause
3 Jan 2025	4.50×	4.75×	+0.25×	Within limit	§7.01(iii)
4 Apr 2025	4.50×	4.25×	−0.25×	Above limit	§7.01(iv)


The limits come from §2 of Fox Factory Holding Corp.’s Third Amendment of 31 July 2024, which replaces §7.01 of the credit agreement. The demo uses this historical version of the clause. All borrower figures and supporting records are synthetic. Read the amendment on SEC EDGAR
Dataset
File	Contents
[terms.json](data/terms.json)	Five hand-reviewed base limits, their fiscal dates or date ranges, and the clause locator for each.
[snapshots.json](data/snapshots.json)	Eight quarterly submissions for Alder Ridge, including financial inputs in USD millions, acquisition election status and an evidence ID.
[borrower_pack.csv](data/borrower_pack.csv)	Seven supporting records. The July 2026 submission deliberately references a missing record to exercise the review path.


The October 2025 snapshot is a precision check. Its leverage is 4.0001× against a 4.00× maximum. Rounding before comparison would hide the excess.
Run locally on Windows
The scaffold has been run with Python 3.12.13, Node.js 24.19 and npm 11. From PowerShell, with Git, uv and Node.js installed:
git clone https://github.com/KameronSB/loan-covenant-monitor.git
Set-Location .\loan-covenant-monitor

uv sync --locked
uv run --locked python --version

Set-Location .\frontend
npm.cmd ci
npm.cmd run build
npm.cmd run dev
Open the local URL printed by Vite, normally http://localhost:5173.
Planned milestones
1. Quarterly assessment. Calculate leverage and signed headroom in Python using Decimal. Serve the result through FastAPI and show the inputs and source clause in React. Missing evidence or an unsupported acquisition election should return Needs review.
2. Covenant extraction. Use LangChain to extract candidate dates and limits with exact source quotes. Evaluate them against the hand-reviewed schedule, including whether each quote supports its assigned date and limit.
3. Analyst review. Use LangGraph to pause a case for analyst input, record the decision and resume the assessment.