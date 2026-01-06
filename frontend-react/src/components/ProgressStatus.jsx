import React from 'react'

export default function ProgressStatus({ status, percent }) {
  return (
    <div className="panel-var p-4">
      <div className="progress"><div className="bar" style={{width: `${percent}%`}} /></div>
      <div className="mt-2 font-semibold">{status}</div>
    </div>
  )
}
