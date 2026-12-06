import { StrictMode, useEffect, useRef } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Link, NavLink, Route, Routes, useLocation } from 'react-router'
import App from './App'
import AnalystPage from './AnalystPage'
import AskPage from './AskPage'
import ChatPage from './ChatPage'
import './index.css'

function NavigationLog() {
  const { pathname, key } = useLocation()
  const lastKey = useRef<string | null>(null)

  useEffect(() => {
    if (lastKey.current === key) return
    lastKey.current = key
    import.meta.hot?.send('lcm:page-view', pathname)
  }, [key, pathname])

  return null
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>
      {import.meta.env.DEV && <NavigationLog />}
      <header className="masthead">
        <div className="masthead-inner">
          <Link to="/" className="wordmark">Loan Covenant Monitor</Link>
          <nav aria-label="Primary">
            <NavLink to="/" end>Case study</NavLink>
            <NavLink to="/analyst">Analyst</NavLink>
            <NavLink to="/chat">AI chat</NavLink>
            <NavLink to="/ask">Ask</NavLink>
          </nav>
        </div>
      </header>

      <Routes>
        <Route path="/" element={<App />} />
        <Route path="/analyst" element={<AnalystPage />} />
        <Route path="/chat" element={<ChatPage />} />
        <Route path="/ask" element={<AskPage />} />
      </Routes>

      <footer className="colophon">
        <a href="https://github.com/KameronSB/loan-covenant-monitor">
          Project repository ↗
        </a>
        <a href="https://www.kameronbains.com">Kameron Bains ↗</a>
      </footer>
    </BrowserRouter>
  </StrictMode>,
)