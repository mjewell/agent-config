---
when: Editing `**/*.ts` or `**/*.tsx`
optional: true
---
# TypeScript

Model variants as discriminated unions, not one shape with optional fields: `{ status: 'loading' } | { status: 'error'; error: Error } | { status: 'ok'; data: T }`, never `{ loading?: boolean; error?: Error; data?: T }`. Each variant then carries exactly the fields it has, and a `switch` on the tag narrows to them.
