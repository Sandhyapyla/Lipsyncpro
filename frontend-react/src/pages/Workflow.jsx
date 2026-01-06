import React, { useState } from 'react'
import Navbar from '../components/Navbar.jsx'
import WorkflowCard from '../components/WorkflowCard.jsx'
import ProgressStatus from '../components/ProgressStatus.jsx'
import ResultPanel from '../components/ResultPanel.jsx'
import useTheme from '../hooks/useTheme.jsx'
import axios from 'axios'

export default function Workflow() {
  const { theme, setTheme } = useTheme()
  const [src, setSrc] = useState('auto')
  const [tgt, setTgt] = useState('en')
  const [gender, setGender] = useState('male')
  const [status, setStatus] = useState('')
  const [percent, setPercent] = useState(0)
  const [sttId, setSttId] = useState(null)
  const [originalPreview, setOriginalPreview] = useState('')
  const [resultUrl, setResultUrl] = useState('')
  const [originalText, setOriginalText] = useState('')
  const [translatedText, setTranslatedText] = useState('')
  const [started, setStarted] = useState(false)

  const detectText = async (input) => {
    setStatus('Submitting for STT...')
    setPercent(30)
    const fd = new FormData()
    if (input.file) {
      fd.append('file', input.file)
      setOriginalPreview(URL.createObjectURL(input.file))
    }
    if (input.drive) fd.append('drive_url', input.drive)
    fd.append('src_lang', src)
    const res = await axios.post('/api/stt', fd)
    setPercent(60)
    setStatus('Detected text')
    setSttId(res.data.id)
    setOriginalText(res.data.transcript || '')
  }

  const startGenerate = async (input) => {
    if (!sttId) {
      await detectText(input)
    }
    setStarted(true)
    setStatus('Starting translation...')
    setPercent(70)
    const fd = new FormData()
    fd.append('stt_id', sttId)
    fd.append('tgt_lang', tgt)
    fd.append('voice_gender', gender)
    const { data } = await axios.post('/api/generate', fd)
    await pollJob(data.id)
  }

  const pollJob = async (id) => {
    while (true) {
      const { data } = await axios.get(`/api/jobs/${id}`)
      setStatus(`${data.status} — ${data.progress || ''}`)
      const p = (data.progress || '').toLowerCase()
      let pct = percent
      if (p.includes('extract')) pct = 20
      else if (p.includes('whisper')) pct = 40
      else if (p.includes('translat')) pct = 60
      else if (p.includes('tts')) pct = 80
      else if (p.includes('wav2lip')) pct = 95
      setPercent(pct)
      if (data.status === 'COMPLETED') {
        setPercent(100)
        setResultUrl(data.download_url)
        setTranslatedText(data.translated_text || '')
        break
      }
      if (data.status === 'FAILED') {
        break
      }
      await new Promise(r => setTimeout(r, 2000))
    }
  }

  return (
    <div className="bg-var min-h-screen">
      <Navbar theme={theme} onToggle={() => setTheme(theme === 'dark' ? 'light' : 'dark')} />
      <div className="max-w-6xl mx-auto p-6">
        <WorkflowCard
          onGenerate={startGenerate}
          src={src}
          tgt={tgt}
          onLang={({ src: s, tgt: t }) => { setSrc(s); setTgt(t) }}
          gender={gender}
          onGender={g => setGender(g)}
        />
        {started && <ProgressStatus status={status} percent={percent} />}
        {started && <ResultPanel originalText={originalText} translatedText={translatedText} resultUrl={resultUrl} downloadUrl={resultUrl} />}
      </div>
    </div>
  )
}
