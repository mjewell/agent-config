export interface ShelfDate {
  year: number;
  month: number;
  day: number;
}

/** Parses an ISO date such as 2026-09-01 into its parts, with months numbered from 1. */
export function parseIsoDate(value: string): ShelfDate {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) {
    throw new Error(`Not an ISO date: ${value}`);
  }
  return { year: date.getUTCFullYear(), month: date.getUTCMonth(), day: date.getUTCDate() };
}

export function formatDate({ year, month, day }: ShelfDate): string {
  return `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
}
