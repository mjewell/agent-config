# The files section

For an overview that covers a codebase's files, filled in under `OVERVIEW.code`. The page works out the groups and the edges to draw, so the data holds only facts read from the code.

- **Sides** are who starts the code, such as a CLI and a CI job, or a server and a worker. Each entry point belongs to one side. A file's group is the set of sides that reach it through imports, so the groups are facts about the code rather than drawn by hand.
- **Imports** list, for each file, the files here it imports, the names it takes, and why in a few words. Type-only names start with `type `. Read them from the code, not from memory.
- The map draws only the imports that decide a file's group: without the edge, some file would be reached from fewer sides. Those are the imports worth questioning. A full import graph is too much to read.
- Picking a file puts it in the middle, with what it imports on one side and what imports it on the other. A file reached from more than one side shows the import chain from each.
- A file's interface is its exported names, plus a script's commands, a server's routes or a class's methods, whether or not they're exported. Give each its own item: `commands` for what is invoked from outside, `exports` for what other files import. An item opens to one of three things:
  - `ex`, an exchange, for a command or route someone invokes;
  - `pc`, pseudocode, for a function that computes something, written as the skill describes, with no line limit;
  - `ts`, a type's definition.
- `inside` names private parts worth knowing, each in a line. `outside` names what a file takes from code the section doesn't cover, such as shared helpers.
- Key each file by its path from the folder the section covers, such as `orders.ts` for `src/api/orders.ts` in a section on `src/api/`, so names fit the map's boxes. Name the folder in the section's lede, and give a file outside it a path that says so, such as `../cli.ts`.
- `lines` is the file's line count, and `tests` its own test file, if it has one.
