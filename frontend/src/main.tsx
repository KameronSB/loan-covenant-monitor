import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, NavLink, Route, Routes } from 'react-router'
import App from './App'
import ChatPage from './ChatPage'
import './index.css'

function navClass({ isActive }: { isActive: boolean }) {
  return `rounded-lg px-3 py-2 focus-visible:outline-indigo-600 ${
    isActive ? 'bg-indigo-50 text-indigo-800' : 'text-slate-600 hover:bg-slate-100'
  }`
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>
      <header className="border-b border-slate-200 bg-white text-slate-900">
        <div className="mx-auto flex max-w-5xl flex-wrap items-center justify-between gap-x-6 gap-y-2 px-4 py-3 sm:px-8">
          <span className="font-semibold tracking-tight">Loan Covenant Monitor</span>
          <nav aria-label="Primary" className="flex gap-1 text-sm font-medium">
            <NavLink to="/" end className={navClass}>Home</NavLink>
            <NavLink to="/chat" className={navClass}>AI chat</NavLink>
          </nav>
        </div>
      </header>

      <Routes>
        <Route path="/" element={<App />} />
        <Route path="/chat" element={<ChatPage />} />
      </Routes>
    </BrowserRouter>
  </StrictMode>,
)