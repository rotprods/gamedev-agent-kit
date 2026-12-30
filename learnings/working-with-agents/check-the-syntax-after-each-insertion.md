---
title: Check the syntax right after you insert code in a shared file
programs: JavaScript, Python
evidence: observed
date: 2026-12-28
status: active
---

# Check the syntax right after you insert code in a shared file

## What happened

Three faults in the same project:

- An agent inserted a map layer by line number, and cut an instruction in two.
- A file called `re.py` hid the Python module with that name.
- `from common import *` replaced a variable called `n`.

## Why

Somebody else had changed the file, so the line numbers were old. And short names collide.

## How to avoid it

1. Insert next to a text that appears only once, not at a line number.
2. Run `node --check file.js` or `python3 -m py_compile file.py` after each change.
3. Do not give a file the name of a standard module, and do not use `import *`.

## How to notice it

There is an error in a line that nobody has touched.
