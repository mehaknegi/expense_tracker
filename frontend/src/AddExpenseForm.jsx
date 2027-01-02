import { useState } from 'react'
import { apiFetch } from './api'

function localToday() {
  const today = new Date()
  const year = today.getFullYear()
  const month = String(today.getMonth() + 1).padStart(2, '0')
  const day = String(today.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

export default function AddExpenseForm({ categories, onAdded }) {
  const [amount, setAmount] = useState('')
  const [categoryId, setCategoryId] = useState(categories[0]?.id ?? '')
  const [spentOn, setSpentOn] = useState(localToday)
  const [note, setNote] = useState('')
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  async function handleSubmit(event) {
    event.preventDefault()
    setSaving(true)
    setMessage('')
    setError('')

    try {
      const response = await apiFetch('/expenses', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          amount,
          category_id: Number(categoryId),
          spent_on: spentOn,
          note: note || null,
        }),
      })

      if (!response.ok) throw new Error()

      setMessage('Expense added')
      setAmount('')
      setNote('')
      onAdded?.()
    } catch {
      setError('Could not add the expense. Please check the details and try again.')
    } finally {
      setSaving(false)
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      {message && <p role="status">{message}</p>}
      {error && <p role="alert">{error}</p>}

      <label>
        Amount
        <input
          name="amount"
          type="number"
          min="0.01"
          step="0.01"
          value={amount}
          onChange={(event) => setAmount(event.target.value)}
          required
        />
      </label>

      <label>
        Category
        <select
          name="category"
          value={categoryId}
          onChange={(event) => setCategoryId(event.target.value)}
          required
        >
          {categories.map((category) => (
            <option key={category.id} value={category.id}>{category.name}</option>
          ))}
        </select>
      </label>

      <label>
        Date
        <input
          name="spent_on"
          type="date"
          max={localToday()}
          value={spentOn}
          onChange={(event) => setSpentOn(event.target.value)}
          required
        />
      </label>

      <label>
        Note
        <input
          name="note"
          type="text"
          maxLength={100}
          value={note}
          onChange={(event) => setNote(event.target.value)}
        />
      </label>

      <button type="submit" disabled={saving || !categoryId}>
        {saving ? 'Saving...' : 'Add expense'}
      </button>
    </form>
  )
}
