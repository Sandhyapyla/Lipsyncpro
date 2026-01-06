import React, { useState, useRef } from 'react'

export default function UploadDropzone({ onReady }) {
  const [active, setActive] = useState(false)
  const [file, setFile] = useState(null)
  const [error, setError] = useState('')
  const [previewUrl, setPreviewUrl] = useState('')
  const inputRef = useRef(null)

  const onDrop = e => {
    e.preventDefault()
    setActive(false)
    const f = e.dataTransfer.files[0]
    handleFile(f)
  }

  const handleFile = f => {
    setError('')
    if (!f) return
    const okTypes = ['video/mp4', 'video/quicktime', 'video/x-matroska', 'video/x-msvideo', 'video/mpeg']
    if (!okTypes.includes(f.type)) {
      setError('Unsupported file type')
      return
    }
    if (f.size > 200 * 1024 * 1024) {
      setError('File too large (max 200MB)')
      return
    }
    setFile(f)
    const url = URL.createObjectURL(f)
    setPreviewUrl(url)
    onReady({ file: f, drive: '' })
  }

  const onBrowse = e => {
    const f = e.target.files[0]
    handleFile(f)
  }

  return (
    <div className="panel-var p-4">
      <div
        className={`dropzone ${active ? 'dropzone-active' : ''}`}
        onDragOver={e => { e.preventDefault(); setActive(true) }}
        onDragLeave={() => setActive(false)}
        onDrop={onDrop}
        onClick={() => inputRef.current.click()}
      >
        <div>Drag and drop your video here, or click to browse</div>
        <input ref={inputRef} type="file" accept="video/*" className="hidden" onChange={onBrowse} />
      </div>
      {error && <div className="mt-2 text-red-400 text-sm">{error}</div>}
      {previewUrl && (
        <div className="mt-3 mx-auto max-w-md">
          <video controls src={previewUrl} className="w-full h-56 rounded-lg border border-border object-contain" />
        </div>
      )}
    </div>
  )
}
