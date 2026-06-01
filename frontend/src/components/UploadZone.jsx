import { useRef, useState } from 'react'

const MAX_SIZE_BYTES = 5 * 1024 * 1024 // 5 MB (FR-04)
const ACCEPTED_EXT = ['.txt', '.csv']

function formatSize(bytes) {
  if (bytes < 1024) return `${bytes} B`
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
  return `${(bytes / (1024 * 1024)).toFixed(2)} MB`
}

export default function UploadZone({
  onFileRead,
  onError,
  onDemoSelect,
  demoFiles = [],
  selectedFile,
  disabled,
}) {
  const [dragging, setDragging] = useState(false)
  const inputRef = useRef(null)

  function handleFile(file) {
    if (!file) return

    const lowerName = file.name.toLowerCase()
    const hasValidExt = ACCEPTED_EXT.some((ext) => lowerName.endsWith(ext))
    if (!hasValidExt) {
      onError('Unsupported file type. Please upload a .txt or .csv file.')
      return
    }

    if (file.size > MAX_SIZE_BYTES) {
      onError(`File is too large (${formatSize(file.size)}). Maximum allowed size is 5 MB.`)
      return
    }

    const reader = new FileReader()
    reader.onload = (e) => {
      onFileRead({ name: file.name, size: file.size }, e.target.result)
    }
    reader.onerror = () => onError('Could not read the file. Please try again.')
    reader.readAsText(file)
  }

  function handleDrop(e) {
    e.preventDefault()
    setDragging(false)
    if (disabled) return
    const file = e.dataTransfer.files?.[0]
    handleFile(file)
  }

  function handleDemo(demo) {
    if (disabled) return
    onDemoSelect(demo)
  }

  return (
    <div className="upload-section">
      <div
        className={`dropzone${dragging ? ' dropzone--active' : ''}${disabled ? ' dropzone--disabled' : ''}`}
        onDragOver={(e) => {
          e.preventDefault()
          if (!disabled) setDragging(true)
        }}
        onDragLeave={() => setDragging(false)}
        onDrop={handleDrop}
        onClick={() => !disabled && inputRef.current?.click()}
        role="button"
        tabIndex={0}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".txt,.csv"
          hidden
          onChange={(e) => handleFile(e.target.files?.[0])}
        />
        <div className="dropzone__icon">⌬</div>
        <p className="dropzone__title">Drop a DNA sample file here</p>
        <p className="dropzone__hint">or click to browse — accepts .txt and .csv (max 5 MB)</p>

        {selectedFile && (
          <div className="file-meta">
            <span className="file-meta__name">{selectedFile.name}</span>
            <span className="file-meta__size">{formatSize(selectedFile.size)}</span>
          </div>
        )}
      </div>

      <div className="demo-row">
        <span className="demo-row__label">Load demo file:</span>
        {demoFiles.map((demo) => (
          <button
            key={demo.id}
            className="demo-btn"
            onClick={() => handleDemo(demo)}
            disabled={disabled}
          >
            {demo.label}
          </button>
        ))}
      </div>
    </div>
  )
}
