import React from 'react'
import { Link } from 'react-router-dom'
import { FaSun, FaMoon } from 'react-icons/fa'

export default function Navbar({ theme, onToggle }) {
  return (
    <div className="flex items-center justify-between mb-6 mt-4">
      <Link to="/" className="flex items-center gap-2 font-bold text-xl">
        <span>💬</span>
        <span>LipSyncPro</span>
      </Link>
      <div className="hidden md:flex items-center gap-3">
        <Link to="/" className="btn-secondary">Home</Link>
        <Link to="/features" className="btn-secondary">Features</Link>
        <Link to="/workflow" className="btn-secondary">Get Started</Link>
        <button aria-label="Toggle theme" className="btn-secondary" onClick={onToggle}>
          {theme === 'dark' ? <FaSun /> : <FaMoon />}
        </button>
      </div>
    </div>
  )
}
