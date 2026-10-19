import { homedir } from 'node:os';
import { join } from 'node:path';

const cfg = {
  shelfFile: process.env.SHELF_FILE ?? join(homedir(), '.shelf.json'),
  dateFormat: 'iso' as const,
};

export default cfg;
