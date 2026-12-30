# What Nazm cannot do yet

Nazm is young. This page lists what is missing in {{VERSION}}, so that you find out here and not halfway
through a project. The exact rules are in the [specification](spec.md).

## One bug to know about

**A program that reads standard input inside a task, while other tasks run, can stop responding.** Read
standard input in `main` and pass the text to your tasks.

## The language

- **Traits are simple.** A type parameter has one bound (`T: Area`, not `T: Area + Show`). There are no trait
  objects, traits with type parameters, associated types, or traits built on other traits.
- **Patterns are simple.** `match` works on enums, numbers, text and `Bool`. There are no range patterns
  (`1..9`) and no patterns that take a record apart; read its fields instead.
- **Loops have no labels.** `break` and `continue` act on the nearest loop.
- **Parameters cannot be changed.** Copy one into a `let mut` name first.
- **No slices with `xs[0..2]`.** Copy the part you need in a loop.
- **A closure cannot capture a list of functions**, or a value that holds functions behind a list. Pass it as
  an argument.
- **Calling a function kept in a field** takes two steps: `let f = h.f`, then `f(2)`.
- **Numbers never convert by themselves.** Write the conversion, for example `Float64(n)`.
- **Text is bytes in UTF-8.** Sorting or changing case by the rules of a human language is not included.
- **A failure such as a division by zero ends the program.** There is no way to catch it. For problems you expect,
  return a `Result`.
- **Very deep recursion ends the program** with `N0408`, or `N0403` in the interpreter.

## Library and packages

- **There is no package website to download from.** A package can use another one from a folder on your
  computer, or from a local registry that you keep.
- **`https` needs OpenSSL 3** on your computer. Nothing else does.
- **No signal handling.** A program cannot react to Ctrl-C.
- **No graphics or window library.**

## Tasks

- **Reading a file, standard input or waiting for another program holds one worker** until it is done. The
  network does not.
- **A deadlock is found only when every task is waiting.** Nazm then stops the program with `N0417`. If only
  some tasks wait for each other, they wait forever.
- **A task cannot be stopped from outside while it only calculates.** It stops at its next wait.

## Calling C

- Only whole numbers (`Int`), `Bool`, text, simple structs and opaque handles can pass between Nazm and C.
  Decimal numbers and C functions with a changing number of arguments cannot.
- Nazm cannot check what C code does. A mistake there can crash your program.
- `nazm run --interpret` cannot call C. `nazm run` and `nazm build` can.

## What the safety checks do not do

- **They are not a sandbox.** Nazm checks a program before it runs. It does not watch or lock in a running
  program. Do not run code you do not trust.
- **Permission to use files is all or nothing.** You cannot allow one folder only.
- **Where data came from is followed through values, not through decisions.** If your program does something
  different because of a secret, Nazm does not notice.
- **Nothing here is certified** for medical, automotive, aviation or similar use.

## Platforms

- **Linux on Intel and AMD** has been tested under emulation only, not on a real machine.
- **Windows** needs an extra compiler package for `nazm run` and `nazm build`: see
  [Install](install.md). Building a DLL is not possible.
- **WebAssembly, small boards, Android and iOS are experimental.** WebAssembly has no tasks and no network.
  Boards have been tested in emulators only.
- **You can debug with `lldb` or `gdb`**, but only lines, functions and simple values are shown.

The [support matrix](support.md) has the details. Did you find something that is not here?
[Tell us on GitHub](https://github.com/Nazm-Lang/nazm/issues).
