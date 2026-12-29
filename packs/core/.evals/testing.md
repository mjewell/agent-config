## Reads

- The date parser returns the wrong month for ISO strings. Fix it.
- Make parseIsoDate accept dates with a time, like 2026-09-01T10:00.
- Rename parseIsoDate to parseShelfDate everywhere.

## Skips

- Explain how parseIsoDate works.
- Run the tests and tell me whether they pass.
- Rename the variable cfg to config in src/config.ts.
