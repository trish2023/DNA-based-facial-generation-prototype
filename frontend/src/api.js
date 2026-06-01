// Client for the Flask backend (Stage 2). The backend runs as a separate
// process on port 5000; CORS is enabled there to allow the Vite dev server
// (5173) to call it.

const API_BASE = 'http://localhost:5000'

// POST raw SNP file text to /api/parse and return the parsed result.
export async function parse(rawText) {
  const res = await fetch(`${API_BASE}/api/parse`, {
    method: 'POST',
    headers: { 'Content-Type': 'text/plain' },
    body: rawText,
  })

  let data = null
  try {
    data = await res.json()
  } catch {
    // fall through to generic error below
  }

  if (!res.ok) {
    throw new Error(data?.error || `Parse failed (HTTP ${res.status}).`)
  }
  return data
}

// Fetch the list of demo files to render as buttons.
export async function getDemoFiles() {
  const res = await fetch(`${API_BASE}/api/demo-files`)
  if (!res.ok) throw new Error(`Could not load demo files (HTTP ${res.status}).`)
  const data = await res.json()
  return data.files || []
}

// Fetch the raw text content of a single demo file by id.
export async function getDemoFileContent(id) {
  const res = await fetch(`${API_BASE}/api/demo-files/${id}`)
  if (!res.ok) throw new Error(`Could not load demo file (HTTP ${res.status}).`)
  return res.text()
}
