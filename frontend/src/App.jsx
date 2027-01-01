import { useEffect, useState } from 'react'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

function App() {
  const [categories, setCategories] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    const loadCategories = async () => {
      try {
        const response = await fetch(`${API_URL}/categories`)
        if (!response.ok) {
          throw new Error(`Request failed with status ${response.status}`)
        }
        setCategories(await response.json())
      } catch {
        setError('Could not load data. Please check your connection and refresh.')
      } finally {
        setLoading(false)
      }
    }

    loadCategories()
  }, [])

  return (
    <main>
      <h1>Expense Tracker</h1>
      {loading && <p>Loading...</p>}
      {error && <p role="alert">Error: {error}</p>}
      {!loading && !error && (
        <ul>
          {categories.map((category) => (
            <li key={category.id}>{category.name}</li>
          ))}
        </ul>
      )}
    </main>
  )
}

export default App
