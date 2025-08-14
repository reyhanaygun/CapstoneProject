import { useEffect, useMemo, useState } from 'react'
import { onAuthStateChanged, signInWithPopup, signOut, User } from 'firebase/auth'
import { auth, googleProvider, db } from '../lib/firebase'
import { analyzeText, fetchEntries, AnalyzeResponse } from '../lib/api'
import { Line } from 'react-chartjs-2'
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from 'chart.js'
import { collection, onSnapshot, orderBy, query, where } from 'firebase/firestore'

ChartJS.register(CategoryScale, LinearScale, PointElement, LineElement, Title, Tooltip, Legend)

export default function App() {
  const [user, setUser] = useState<User | null>(null)
  const [text, setText] = useState('')
  const [submitting, setSubmitting] = useState(false)
  const [entries, setEntries] = useState<AnalyzeResponse[]>([])

  useEffect(() => {
    const unsub = onAuthStateChanged(auth, (u) => setUser(u))
    return () => unsub()
  }, [])

  useEffect(() => {
    if (!user) {
      setEntries([])
      return
    }
    // Live read from Firestore for immediate chart updates
    const q = query(
      collection(db, 'entries'),
      where('userId', '==', user.uid),
    )
    const unsub = onSnapshot(q, (snap) => {
      const data = snap.docs.map((d) => {
        const v = d.data() as any
        return {
          id: d.id,
          userId: v.userId,
          text: v.text,
          sentimentScore: v.sentimentScore,
          sentimentMagnitude: v.sentimentMagnitude,
          createdAt: (v.createdAt?.toDate?.() ?? new Date(v.createdAt)).toISOString(),
        } as AnalyzeResponse
      })
      data.sort((a, b) => new Date(a.createdAt).getTime() - new Date(b.createdAt).getTime())
      setEntries(data)
    })
    return () => unsub()
  }, [user])

  const chartData = useMemo(() => {
    const labels = entries.map((e) => new Date(e.createdAt).toLocaleString())
    const data = entries.map((e) => e.sentimentScore)
    return {
      labels,
      datasets: [
        {
          label: 'Sentiment Score',
          data,
          borderColor: 'rgb(59, 130, 246)',
          backgroundColor: 'rgba(59, 130, 246, 0.5)',
          tension: 0.2,
        },
      ],
    }
  }, [entries])

  async function handleLogin() {
    await signInWithPopup(auth, googleProvider)
  }

  async function handleLogout() {
    await signOut(auth)
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!user || !text.trim()) return
    setSubmitting(true)
    try {
      await analyzeText({ userId: user.uid, text })
      setText('')
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="border-b bg-white">
        <div className="mx-auto max-w-3xl px-4 py-4 flex items-center justify-between">
          <h1 className="text-xl font-semibold">Mood Journal</h1>
          <div>
            {user ? (
              <div className="flex items-center gap-3">
                <span className="text-sm text-gray-600">{user.displayName || user.email}</span>
                <button onClick={handleLogout} className="rounded bg-gray-200 px-3 py-1 text-sm hover:bg-gray-300">Logout</button>
              </div>
            ) : (
              <button onClick={handleLogin} className="rounded bg-blue-600 px-4 py-2 text-white hover:bg-blue-700">Login with Google</button>
            )}
          </div>
        </div>
      </header>

      <main className="mx-auto max-w-3xl px-4 py-6 space-y-6">
        {user && (
          <form onSubmit={handleSubmit} className="bg-white rounded border p-4 space-y-3">
            <label className="block text-sm font-medium text-gray-700">How are you feeling today?</label>
            <textarea
              className="w-full rounded border px-3 py-2 focus:outline-none focus:ring focus:border-blue-300"
              rows={4}
              value={text}
              onChange={(e) => setText(e.target.value)}
              placeholder="Write your journal entry..."
            />
            <div className="flex justify-end">
              <button
                type="submit"
                disabled={submitting || !text.trim()}
                className="rounded bg-blue-600 px-4 py-2 text-white disabled:opacity-50"
              >
                {submitting ? 'Submitting...' : 'Analyze & Save'}
              </button>
            </div>
          </form>
        )}

        <section className="bg-white rounded border p-4">
          <h2 className="text-lg font-semibold mb-3">Mood Over Time</h2>
          <div className="h-64">
            <Line data={chartData} options={{
              responsive: true,
              plugins: { legend: { position: 'top' as const }, title: { display: false, text: '' } },
              scales: { y: { suggestedMin: -1, suggestedMax: 1 } },
            }} />
          </div>
        </section>
      </main>
    </div>
  )
}
