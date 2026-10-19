import { describe, expect, it } from 'vitest';
import { parseIsoDate } from './dates.js';

describe('parseIsoDate', () => {
  it('reads the year and day', () => {
    const date = parseIsoDate('2026-09-01');
    expect(date.year).toBe(2026);
    expect(date.day).toBe(1);
  });

  it('rejects text that is not a date', () => {
    expect(() => parseIsoDate('soon')).toThrow('Not an ISO date');
  });
});
