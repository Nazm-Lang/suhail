# Versions and stability

Nazm {{VERSION}} is a **preview**. Until version 1.0, a new release may change the language, the standard
library or the tools, and your program may need changes. The release notes say what changed.

## What 1.0 will promise

> A program that is valid under Nazm 1.0, and uses only the stable parts, does not quietly change its meaning
> under a later 1.x release.

This is a plan, not a promise you have today. From 1.0, the numbers will mean:

| Release | What it may bring |
| --- | --- |
| **1.0.1**, 1.0.2 … | fixes only |
| **1.1**, 1.2 … | new features; programs that worked keep working |
| **2.0** | changes that can break a program, each one listed |

A fix for a security problem, or for a case where Nazm does not follow its own
[specification](spec.md), may refuse a program that was accepted before. Nazm will then say which rule was
broken. It will not run the program with a different result.

## What you can rely on

- **Error codes** such as `N0300` keep their meaning, so you can search for them. The **words** of a message
  may get better in any release.
- **JSON output** names its format and version, for example `nazm.diagnostic/1`. If the format changes in a
  way that could break a reader, the number changes too.

## What will not be promised

- How fast a program runs, or how much memory it uses.
- How Nazm works inside, including its cache files.
- The experimental parts: smart contracts, GPU kernels, small boards, WebAssembly, Android and iOS.

## Advice for now

Note the version you use (`nazm --version`) beside your project, read
[what is new](releases/{{VERSION}}.md) before you update, and run your tests after.
