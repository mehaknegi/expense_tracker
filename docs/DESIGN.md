# Design

## Data model

```mermaid
erDiagram
    users ||--o{ budgets : sets
    users ||--o{ expenses : records
    categories ||--o{ expenses : groups

    users {
        int id PK
        string browser_id UK
        datetime created_at
    }
    categories {
        int id PK
        string name UK
    }
    budgets {
        int id PK
        int user_id FK
        string month "YYYY-MM"
        int amount_paise
    }
    expenses {
        int id PK
        int user_id FK
        int category_id FK
        int amount_paise
        date spent_on
        string note
        datetime created_at
        datetime deleted_at "empty if not deleted"
    }
```

## Rules
- A user represents one browser; there is no login.
- Categories: Food, Travel, Bills, Shopping, Other. Seeding twice adds no duplicates.
- One budget per user per month (unique user_id and month).
- Money is stored as whole paise.
- Delete sets deleted_at; lists and totals skip those rows.
- Two first requests at once must not create two users.
- Foreign keys are switched on for SQLite.
## API

Every request except `/categories` sends the header `X-Client-ID`.

| Method and path | Purpose | Success | Story |
|---|---|---|---|
| GET /categories | List categories | 200 | US2 |
| POST /expenses | Add an expense | 201 | US2 |
| GET /expenses?month=&category_id= | List and filter, newest first | 200 | US3, US7 |
| PUT /expenses/{id} | Edit an expense | 200 | US4 |
| DELETE /expenses/{id} | Mark as deleted | 204 | US4 |
| POST /expenses/{id}/restore | Undo a delete | 200 | US4 |
| PUT /budgets/{month} | Set or change a budget | 200 | US5 |
| GET /summary?month= | Totals, budget, safe to spend, last month | 200 | US6, US8 |
| GET /expenses/export?month=&category_id= | Download CSV (Could) | 200 | US9 |

### Errors
- 422: invalid input, or a missing or badly formed client ID
- 404: the expense does not exist or belongs to another user

### Decisions
- The Undo button shows for 5 seconds; the server does not enforce the time limit.
- Safe to spend today is returned only for the current month.

## Screens

### Home
```
[ Month ]
Safe to spend today: ₹___
Spent: ₹___   Left: ₹___   Last month: ₹___
[ Amount ] [ Category ] [ Date: today ] [ Note ] [ Add ]
Spending by category
```

### Expenses
```
[ Month filter ] [ Category filter ] [ Clear ]
Date | Category | Note | Amount | Edit | Delete
"Expense deleted"  [ Undo ]
```

### Budget
```
[ Month ] [ Budget amount ] [ Save ]
```
Note shown to users: clearing browser data loses access to your expenses.

## Screens
Bottom navigation: Home, Expenses, Budget.

| Screen | Contents |
|---|---|
| Welcome (no budget or expenses) | Set my budget, Add my first expense, browser data note |
| Home | Safe to spend today, budget, spent, left, last month, category bars |
| Expenses | Add form (amount, category, date, note); month and category filters; list grouped by day; Edit, Delete, Undo |
| Budget | Month, amount, Save, browser data warning |

All screens that load data have loading and error states.

### Built after the core app
- Calendar on Home: each day shows no spending, within or over (monthly budget / days in month).
- AI saving tips on Home: only category totals are sent, the key stays on the server, and the app works if the AI call fails.

Wireframes are in docs/wireframes/.

## Architecture

```mermaid
flowchart LR
    B["Browser: React app on Vercel<br/>browser ID in localStorage"]
    A["FastAPI on Render<br/>routes, services, models"]
    D[("PostgreSQL on Neon<br/>SQLite locally")]
    H["Hugging Face<br/>AI tips"]
    B -->|"HTTPS, JSON, X-Client-ID"| A
    A --> D
    A -->|"category totals only"| H
```