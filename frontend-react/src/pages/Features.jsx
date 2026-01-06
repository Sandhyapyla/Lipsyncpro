import React from 'react'
import Navbar from '../components/Navbar.jsx'
import useTheme from '../hooks/useTheme.jsx'
import { Link } from 'react-router-dom'

const features = [
  { title: 'Multilingual dubbing', desc: 'Translate and dub into 6+ languages', icon: '🌍' },
  { title: 'AI lip matching', desc: 'Frame-accurate lip-sync for realistic mouth movements.', icon: '🧠' },
  { title: 'Batch export', desc: 'Process multiple clips in parallel and download in one click.', icon: '⚡' },
]

export default function Features() {
  const { theme, setTheme } = useTheme()
  return (
    <div className="bg-var min-h-screen">
      <Navbar theme={theme} onToggle={() => setTheme(theme === 'dark' ? 'light' : 'dark')} />
      <div className="max-w-6xl mx-auto p-6">
      <div className="panel-var p-6 mb-6 text-center">
        <h1 className="text-3xl font-bold mb-2">Powerful features for perfect lip sync</h1>
        <p className="muted mb-4">Everything you need to translate, dub, and sync your videos with studio-quality results.</p>
        <div className="muted">Explore capabilities below.</div>
      </div>

      <div className="grid md:grid-cols-3 gap-4 mb-6">
        {features.map((f, i) => (
          <div key={i} className="panel-var p-4">
            <div className="text-2xl">{f.icon}</div>
            <div className="font-semibold mt-2">{f.title}</div>
            <div className="muted mt-1">{f.desc}</div>
          </div>
        ))}
      </div>

      <div className="panel-var p-6">
        <h2 className="font-semibold mb-3 text-center">Workflow</h2>
        <div className="grid md:grid-cols-4 gap-4">
          <div className="panel-var p-4 text-center">
            <div className="text-2xl">⬆️</div>
            <div className="mt-2">Upload video</div>
          </div>
          <div className="panel-var p-4 text-center">
            <div className="text-2xl">🗣️</div>
            <div className="mt-2">AI speech-to-text</div>
          </div>
          <div className="panel-var p-4 text-center">
            <div className="text-2xl">🔁</div>
            <div className="mt-2">Translate & synthesize</div>
          </div>
          <div className="panel-var p-4 text-center">
            <div className="text-2xl">🎬</div>
            <div className="mt-2">Lip-sync & download</div>
          </div>
        </div>
      </div>
      </div>
    </div>
  )
}
