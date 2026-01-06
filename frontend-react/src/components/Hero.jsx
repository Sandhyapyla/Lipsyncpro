import React from 'react'
import { Link } from 'react-router-dom'

export default function Hero() {
  return (
    <div className="panel-var hero-neon hero-full p-12 w-full">
      <div className="mx-auto max-w-3xl text-center">
        <h1 className="text-4xl md:text-6xl font-bold leading-tight">
          Turn videos into multilingual, lip‑synced stories instantly.
        </h1>
        <p className="muted mt-4 text-lg">
          Upload a short clip, pick source and target languages, choose male or female voice, and get a perfectly
          lip‑synced result ready to share.
        </p>
        <div className="flex items-center justify-center gap-3 mt-5">
          <Link to="/workflow" className="cta-primary">Get Started</Link>
          <Link to="/features" className="cta-secondary">Learn More</Link>
        </div>
        <div className="flex items-center justify-center gap-2 mt-6 flex-wrap">
          <span className="step">~1 min clips</span>
          <span className="step">6+ languages</span>
          <span className="step">Fast processing</span>
        </div>
        <div className="mt-16 md:mt-20 muted">LipSyncPro — AI‑powered lip‑sync translation</div>
      </div>
    </div>
  )
}
