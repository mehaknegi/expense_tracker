import { useEffect, useState } from 'react'
import { apiFetch } from './api'

export default function ExpenseList({ categories, refreshKey }) {
  const [expenses, setExpenses] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [version, setVersion] = useState(0)
  const [editing, setEditing] = useState(null)
  const [deletedId, setDeletedId] = useState(null)

  useEffect(() => {
    let active = true
    apiFetch('/expenses')
      .then((response) => {
        if (!response.ok) throw new Error()
        return response.json()
      })
      .then((data) => active && setExpenses(data))
      .catch(() => active && setError('Could not load expenses.'))
      .finally(() => active && setLoading(false))
    return () => { active = false }
  }, [refreshKey, version])

  // Hide the Undo button after 5 seconds
  useEffect(() => {
    if (deletedId === null) return
    const timer = setTimeout(() => setDeletedId(null), 5000)
    return () => clearTimeout(timer)
  }, [deletedId])

  async function send(path, options) {
    setError('')
    try {
      const response = await apiFetch(path, options)
      if (!response.ok) throw new Error()
      setVersion((value) => value + 1)
      return true
    } catch {
      setError('That did not work. Please check the details and try again.')
      return false
    }
  }

  async function remove(id) {
    if (await send(`/expenses/${id}`, { method: 'DELETE' })) setDeletedId(id)
  }

  async function undo() {
    if (await send(`/expenses/${deletedId}/restore`, { method: 'POST' })) setDeletedId(null)
  }

  async function save(event) {
    event.preventDefault()
    const { id, amount, category_id, spent_on, note } = editing
    const saved = await send(`/expenses/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ amount, category_id: Number(category_id), spent_on, note: note || null }),
    })
    if (saved) setEditing(null)
  }

  const change = (field) => (event) => setEditing({ ...editing, [field]: event.target.value })

  if (loading) return <p>Loading expenses...</p>

  return (
    <section>
      {error && <p role="alert">{error}</p>}
      {deletedId !== null && <p>Expense deleted <button onClick={undo}>Undo</button></p>}
      {!error && !expenses.length && <p>No expenses yet.</p>}
      <ul>
        {expenses.map((expense) => (
          <li key={expense.id}>
            {editing?.id === expense.id ? (
              <form onSubmit={save}>
                <input type="number" min="0.01" max="100000" step="0.01" value={editing.amount} onChange={change('amount')} required />
                <select value={editing.category_id} onChange={change('category_id')}>
                  {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
                </select>
                <input type="date" max={new Date().toLocaleDateString('en-CA')} value={editing.spent_on} onChange={change('spent_on')} required />
                <input maxLength={100} value={editing.note} onChange={change('note')} />
                <button type="submit">Save</button>
                <button type="button" onClick={() => setEditing(null)}>Cancel</button>
              </form>
            ) : (
              <>
                {expense.spent_on} — {expense.category_name} — ₹{(expense.amount_paise / 100).toFixed(2)}
                {expense.note ? ` — ${expense.note}` : ''}{' '}
                <button onClick={() => setEditing({ ...expense, amount: String(expense.amount_paise / 100), note: expense.note ?? '' })}>Edit</button>
                <button onClick={() => remove(expense.id)}>Delete</button>
              </>
            )}
          </li>
        ))}
      </ul>
    </section>
  )
}