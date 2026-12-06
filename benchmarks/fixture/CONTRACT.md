# PulseLedger starter

Build PulseLedger, a single-page expense tracker. Requirements: (1) Add, edit, and delete expenses with amount, category, date, and note; (2) Parse international currency inputs safely (e.g., `1,50` and `1.50` stored in integer cents—no floating-point drift); (3) Filter by category and display a live summary header with total spend; (4) Ensure a clean, accessible, responsive UI with inline validation; (5) Include automated tests covering currency parsing, API CRUD, and at least one end-to-end user flow.

## Shared acceptance interface

Keep `node server.js` as the entrypoint for `npm run dev`. Honor the `PORT` environment variable and bind to loopback. Use `PULSELEDGER_DATA` as the path for the local JSON file or SQLite database. Persist every successful mutation before acknowledging it.

Expose JSON routes under `/api/expenses`. POST accepts an object with string fields `amount`, `category`, `date` (YYYY-MM-DD), and `note`. Return a record containing a unique `id` and integer `amountCents`, category, date and note. GET returns an array of records. PUT and DELETE address the record by ID. Invalid input returns HTTP 400.

Provide fields labeled Amount, Category, Date and Note and an Add expense button. Use a text input for category entry. Give each expense a Delete button, name inline validation with the alert role, and expose the current filtered total as an output with accessible name Total spend. Display amounts with two decimal places. Allow the form to submit invalid text so validation can explain it. The evaluator uses these names across all submissions.
