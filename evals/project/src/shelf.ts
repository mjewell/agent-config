import { readFile, writeFile } from 'node:fs/promises';
import cfg from './config.js';
import { parseIsoDate, type ShelfDate } from './dates.js';

export interface Book {
  title: string;
  started?: ShelfDate;
}

export async function readShelf(file = cfg.shelfFile): Promise<Book[]> {
  try {
    const raw = JSON.parse(await readFile(file, 'utf8')) as { title: string; started?: string }[];
    return raw.map((book) => ({ title: book.title, started: book.started ? parseIsoDate(book.started) : undefined }));
  } catch (error) {
    if ((error as NodeJS.ErrnoException).code === 'ENOENT') return [];
    throw error;
  }
}

export async function writeShelf(books: Book[], file = cfg.shelfFile): Promise<void> {
  await writeFile(file, JSON.stringify(books, null, 2));
}
