import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Link, NavLink, Route, Routes } from 'react-router'
import App from './App'
import AskPage from './AskPage'
import ChatPage from './ChatPage'
import './index.css'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>
      <header className="masthead">
        <div className="masthead-inner">
          <Link to="/" className="wordmark">Loan Covenant Monitor</Link>
          <nav aria-label="Primary">
            <NavLink to="/" end>Case study</NavLink>
            <NavLink to="/chat">AI chat</NavLink>
            <NavLink to="/ask">Ask</NavLink>
            <a href="https://www.kameronbains.com" className="external-link">Kameron Bains</a>
            <a href="https://github.com/KameronSB/loan-covenant-monitor" className="external-link">Github Repo</a>
          </nav>
        </div>
      </header>
      <Routes>
        <Route path="/" element={<App />} />
        <Route path="/chat" element={<ChatPage />} />
        <Route path="/ask" element={<AskPage />} />
      </Routes>
      <footer className="colophon">
        <span>Loan Covenant Monitor</span>
        <a href="https://www.kameronbains.com">Kameron Bains ↗</a>
      </footer>
    </BrowserRouter>
  </StrictMode>,
)
