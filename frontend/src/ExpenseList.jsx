import { useEffect, useState } from 'react'
import { apiFetch } from './api'

export default function ExpenseList({ refreshKey }) {
  const [expenses, setExpenses] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true

    async function loadExpenses() {
      setLoading(true)
      setError('')
      try {
        const response = await apiFetch('/expenses')
        if (!response.ok) throw new Error()
        const data = await response.json()
        if (active) setExpenses(data)
      } catch {
        if (active) setError('Could not load expenses.')
      } finally {
        if (active) setLoading(false)
      }
    }

    loadExpenses()
    return () => { active = false }
  }, [refreshKey])

  if (loading) return <p>Loading expenses...</p>
  if (error) return <p role="alert">{error}</p>
  if (!expenses.length) return <p>No expenses yet.</p>

  return (
    <ul>
      {expenses.map((expense) => (
        <li key={expense.id}>
          {expense.spent_on} — {expense.category_name} — ₹{(expense.amount_paise / 100).toFixed(2)}
          {expense.note ? ` — ${expense.note}` : ''}
        </li>
      ))}
    </ul>
  )
}
