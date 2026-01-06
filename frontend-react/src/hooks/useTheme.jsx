import { useEffect, useState } from 'react'

export default function useTheme() {
  const [theme, setTheme] = useState('dark')
  useEffect(() => {
    const saved = localStorage.getItem('lipsyncpro_theme')
    if (saved) setTheme(saved)
  }, [])
  useEffect(() => {
    localStorage.setItem('lipsyncpro_theme', theme)
    const body = document.body
    if (theme === 'light') body.classList.add('theme-light')
    else body.classList.remove('theme-light')
  }, [theme])
  return { theme, setTheme }
}
