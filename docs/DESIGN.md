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