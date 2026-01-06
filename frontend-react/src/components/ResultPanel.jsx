import React from 'react'

export default function ResultPanel({ originalText, translatedText, resultUrl, downloadUrl }) {
  return (
    <div className="panel-var p-4 space-y-4">
      <div>
        <div className="muted mb-1">Original Text</div>
        <div className="text-sm whitespace-pre-wrap">{originalText || ''}</div>
      </div>
      <div>
        <div className="muted mb-1">Translated Text</div>
        <div className="text-sm whitespace-pre-wrap">{translatedText || ''}</div>
      </div>
      <div>
        <div className="muted mb-1">Lip‑Synced Video</div>
        {resultUrl ? (
          <div className="mx-auto max-w-md">
            <video controls src={resultUrl} className="w-full h-56 rounded-lg border border-border object-contain" />
          </div>
        ) : <div className="step">No result yet</div>}
      </div>
      <div>
        {downloadUrl ? <a className="btn" href={downloadUrl}>Download Video</a> : null}
      </div>
    </div>
  )
}
