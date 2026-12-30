---
title: When a tool hangs, try it with an empty program
programs: macOS 26.5, Clang 17, Clang 22.1
evidence: measured
date: 2026-12-30
status: active
---

# When a tool hangs, try it with an empty program

## What happened

The tests of a C++ project ran in half a second. With the address sanitizer they were stopped after 40
seconds, with no message. It looked like a fault in our code. Then we built this with the same option:

```cpp
int main() { return 0; }
```

It hung too, with Apple clang 17 on macOS 26.5. With Clang 22.1 from Homebrew, the same tests passed with
the sanitizer on.

## Why

The fault was in the tool on that system, not in the code that it was checking.

## How to avoid it

1. Run the tool on the smallest input that exists before you look for the fault in your code.
2. If the tool is broken there, use another version of it.
3. If there is no other version, write "not run" in the report. Do not count it as passed.

## How to notice it

It stops without a message, and the time does not depend on what you give it.
