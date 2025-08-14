const BASE_URL = import.meta.env.VITE_BACKEND_URL || 'http://localhost:8000'

export type AnalyzePayload = {
  userId: string
  text: string
}

export type AnalyzeResponse = {
  id: string
  userId: string
  text: string
  sentimentScore: number
  sentimentMagnitude: number
  createdAt: string
}

export async function analyzeText(payload: AnalyzePayload): Promise<AnalyzeResponse> {
  const res = await fetch(`${BASE_URL}/analyze`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })
  if (!res.ok) {
    throw new Error(`Analyze failed: ${res.status}`)
  }
  return res.json()
}

export async function fetchEntries(userId: string): Promise<AnalyzeResponse[]> {
  const res = await fetch(`${BASE_URL}/entries/${encodeURIComponent(userId)}`)
  if (!res.ok) {
    throw new Error(`Fetch entries failed: ${res.status}`)
  }
  return res.json()
}
