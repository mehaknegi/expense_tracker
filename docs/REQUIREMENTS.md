# Requirements

## User research (1 Jan 2027, 3 students)

| Finding | Students | Requirement |
|---|---|---|
| Have run short of money | 3 of 3 | Show spent, left and safe to spend today |
| Mainly pay by UPI | 3 of 3 | Manual entry that is quick for small payments |
| Skip logging (busy, forgetful or lazy) | 3 of 3 | Amount and category, date defaults to today, note optional |
| Want to know money saved or left | 3 of 3 | Monthly summary against budget |
| Want comparison with last month | 1 of 3 | Compare totals in monthly summary |
| Do not want SMS reading or bank linking | 1 of 3 | No SMS or bank access |

## Future work
Automatic tracking, daily reminders, savings goals.

## Limitations
Only 3 students were asked. A browser ID separates data but is not secure login.

## Persona
A college student on a monthly allowance who pays mainly by UPI and often forgets to note small expenses.

## Scope
**Must:** add, view, edit and delete (with undo) expenses; monthly budget and safe to spend today; filters; monthly summary.
**Could:** CSV export, category chart.
**Out of scope:** login, SMS or bank access, automatic tracking, reminders, savings goals, ads.

## User stories
Numbers in brackets are GitHub issues, where each checklist is tracked.

**US1 [Must] Use without signing up (#5)**
- A random ID is created on the first visit and reused
- Requests without a valid ID are rejected; each ID sees only its own data
- The app warns that clearing browser data loses access

**US2 [Must] Add expense (#6)**
- Amount and category required, date defaults to today, note optional
- Money is stored as paise
- Invalid input returns 422 and the form shows a clear message

**US3 [Must] View expenses (#7)**
- Newest first, with empty, loading and error states

**US4 [Must] Edit and delete (#8)**
- Edits follow the same validation as adding
- A deleted expense can be restored within 5 seconds
- A missing or another ID's expense returns 404

**US5 [Must] Monthly budget (#9)**
- Above zero, one per month; changing a month does not affect others

**US6 [Must] Safe to spend today (#9)**
- Daily limit = (budget - spent before today) / days left including today, rounded down, never below 0
- Left today = limit - spent today; overspending shows 0 and the extra amount
- No budget shows a prompt; dates use India time
- Shows this month's total spent and remaining budget

**US7 [Must] Filter by month and category (#11)**
- Filters work alone or together and can be cleared

**US8 [Must] Monthly summary (#12)**
- Category totals match the month's expenses
- Shows last month's total; an empty month shows a message

**US9 [Could] Export and chart (#13, #14)**
- CSV contains only this browser's filtered expenses
- Chart matches the summary

**US10 [Must] Live app (#10, #16)**
- Must features work online and data survives a restart
- README has setup steps and the link


## Validation rules
Amount above 0, at most 2 decimals, maximum ₹1,00,000. Date not in the future. Category from a fixed list: Food, Travel, Shopping, Recharge, Other. Note up to 100 characters.