import React, { useState } from 'react'
import UploadDropzone from './UploadDropzone.jsx'

export default function WorkflowCard({ onDetect, onGenerate, src, tgt, onLang, gender, onGender }) {
  const [input, setInput] = useState({ file: null, drive: '' })
  return (
    <div id="get-started" className="panel-var p-6">
      <h2 className="text-xl font-semibold mb-1">Step 1: Upload Your Video</h2>
      <p className="muted mb-3">Upload a video file to start the AI lip-sync translation process.</p>
      <UploadDropzone onReady={setInput} />
      <div className="mt-4">
        <div className="muted mb-1">Or paste Google Drive file URL/ID</div>
        <input className="input-var w-full"
               placeholder="https://drive.google.com/file/d/FILE_ID/view?usp=sharing"
               value={input.drive}
               onChange={e => setInput(prev => ({...prev, drive: e.target.value}))} />
      </div>
      <div className="mt-4 grid md:grid-cols-2 gap-4">
        <div>
          <div className="muted mb-1">Source language</div>
          <select className="select-var w-full" value={src} onChange={e => onLang({ src: e.target.value, tgt })}>
            <option value="auto">Auto detect</option>
            <option value="en">English</option>
            <option value="hi">Hindi</option>
            <option value="te">Telugu</option>
            <option value="es">Spanish</option>
            <option value="fr">French</option>
          </select>
        </div>
        <div>
          <div className="muted mb-1">Target language</div>
          <select className="select-var w-full" value={tgt} onChange={e => onLang({ src, tgt: e.target.value })}>
            <option value="en">English</option>
            <option value="hi">Hindi</option>
            <option value="te">Telugu</option>
            <option value="es">Spanish</option>
            <option value="fr">French</option>
          </select>
        </div>
      </div>
      <div className="mt-4">
        <div className="muted mb-1">Voice settings</div>
        <div className="flex gap-2">
          <button
            className={`btn-secondary ${gender === 'male' ? 'active' : ''}`}
            aria-pressed={gender === 'male'}
            onClick={() => onGender('male')}
          >
            Male
          </button>
          <button
            className={`btn-secondary ${gender === 'female' ? 'active' : ''}`}
            aria-pressed={gender === 'female'}
            onClick={() => onGender('female')}
          >
            Female
          </button>
        </div>
      </div>
      <div className="mt-4">
        <button className="btn w-full" onClick={() => onGenerate(input)}>Generate Lip-Synced Video</button>
      </div>
    </div>
  )
}
