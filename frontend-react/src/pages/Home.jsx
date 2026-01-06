import React, { useState } from 'react'
import Navbar from '../components/Navbar.jsx'
import Hero from '../components/Hero.jsx'
import useTheme from '../hooks/useTheme.jsx'

export default function Home() {
  const { theme, setTheme } = useTheme()

  return (
    <div className="bg-var min-h-screen">
      <Navbar theme={theme} onToggle={() => setTheme(theme === 'dark' ? 'light' : 'dark')} />
      <Hero />
    </div>
  )
}
