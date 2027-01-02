import { useEffect, useState } from 'react'
import AddExpenseForm from './AddExpenseForm'
import ExpenseList from './ExpenseList'
import { apiFetch } from './api'

function App() {
  const [categories, setCategories] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [refreshKey, setRefreshKey] = useState(0)

  useEffect(() => {
    const loadCategories = async () => {
      try {
        const response = await apiFetch('/categories')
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
      <p>Clearing browser data will lose access to your expenses.</p>
      {loading && <p>Loading...</p>}
      {error && <p role="alert">Error: {error}</p>}
      {!loading && !error && (
        <>
          <AddExpenseForm
            categories={categories}
            onAdded={() => setRefreshKey((value) => value + 1)}
          />
          <ExpenseList categories={categories} refreshKey={refreshKey} />
        </>
      )}
    </main>
  )
}

export default App
