#!/usr/bin/env node
import { formatDate, parseIsoDate } from './dates.js';
import { readShelf, writeShelf } from './shelf.js';

const [command, ...args] = process.argv.slice(2);

if (command === 'add') {
  const [title, flag, started] = args;
  const books = await readShelf();
  books.push({ title, started: flag === '--started' ? parseIsoDate(started) : undefined });
  await writeShelf(books);
} else if (command === 'list') {
  for (const book of await readShelf()) {
    console.log(book.started ? `${book.title} (since ${formatDate(book.started)})` : book.title);
  }
} else {
  console.error('Usage: shelf add <title> [--started <date>] | shelf list');
  process.exit(1);
}
