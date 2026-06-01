import { useEffect, useState } from 'react'
import UploadZone from './components/UploadZone.jsx'
import { parse, getDemoFiles, getDemoFileContent } from './api.js'

// UI states: idle -> loading -> result | error
export default function App() {
  const [status, setStatus] = useState('idle')
  const [selectedFile, setSelectedFile] = useState(null)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [demoFiles, setDemoFiles] = useState([])

  useEffect(() => {
    getDemoFiles()
      .then(setDemoFiles)
      .catch(() => setDemoFiles([]))
  }, [])

  async function handleDemoSelect(demo) {
    setError(null)
    setResult(null)
    setStatus('loading')
    try {
      const content = await getDemoFileContent(demo.id)
      await handleFileRead({ name: demo.filename, size: new Blob([content]).size }, content)
    } catch (err) {
      setSelectedFile({ name: demo.filename, size: 0 })
      setError(err.message || 'Could not load the demo file.')
      setStatus('error')
    }
  }

  async function handleFileRead(meta, rawText) {
    setSelectedFile(meta)
    setError(null)
    setResult(null)
    setStatus('loading')
    try {
      const data = await parse(rawText)
      setResult(data)
      setStatus('result')
    } catch (err) {
      setError(err.message || 'Something went wrong while parsing the file.')
      setStatus('error')
    }
  }

  function handleError(message) {
    setSelectedFile(null)
    setResult(null)
    setError(message)
    setStatus('error')
  }

  return (
    <div className="app">
      <header className="app__header">
        <h1 className="app__title">DNA to Face Composite Generator</h1>
        <p className="app__subtitle">
          Stage 1: Upload a DNA sample file
        </p>
      </header>

      <UploadZone
        onFileRead={handleFileRead}
        onError={handleError}
        onDemoSelect={handleDemoSelect}
        demoFiles={demoFiles}
        selectedFile={selectedFile}
        disabled={status === 'loading'}
      />

      {status === 'loading' && (
        <div className="panel panel--info">Reading and parsing SNP markers…</div>
      )}

      {status === 'error' && (
        <div className="panel panel--error">
          <strong>Error:</strong> {error}
          <p className="panel__hint">Try a "Load demo file" button above to recover.</p>
        </div>
      )}

      {status === 'result' && result && (
        <div className="panel panel--result">
          <div className="result__summary">
            <span className="result__stat">
              Parsed SNPs: <strong>{result.parsed_count}</strong>
            </span>
            <span className="result__stat">
              Recognized: <strong>{result.recognized_count}</strong>
            </span>
            <span className="result__stat">
              Face key: <code>{result.face_key}</code>
            </span>
          </div>
          <p className="result__note">
            Raw /api/parse response from the Flask backend:
          </p>
          <pre className="result__json">{JSON.stringify(result, null, 2)}</pre>
        </div>
      )}
    </div>
  )
}
