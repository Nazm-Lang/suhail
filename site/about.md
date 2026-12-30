# About Nazm

Nazm is a programming language for writing programs that are fast and hard to get wrong. It is checked
before it runs, and it becomes a normal program for your computer.

## What makes it different

- **Mistakes are found early.** Nazm checks the whole program first, and explains each mistake with the
  line it is on and, where it can, how to fix it.
- **No memory work.** Memory is given back as soon as it is no longer needed. There is no garbage collector
  to pause your program, and nothing for you to free by hand.
- **You can see what a program may touch.** A function that reads files or uses the network says so. If it
  does not say so, Nazm refuses to compile it.
- **Several things at once, safely.** Tasks cannot share memory that changes, so they cannot spoil each
  other's work, and every task ends before the block that started it does.
- **Made for people and for AI tools.** Messages come as text for you and as data for editors and coding
  agents. See [Lower AI costs](token-cost.md).

## A small program

```nazm
trait Area {
    fn area(self: Self) -> Int;
}

struct Rect {
    w: Int,
    h: Int,
}

impl Area for Rect {
    fn area(self: Rect) -> Int { self.w * self.h }
}

fn doubled[T: Area](shape: T) -> Int {
    shape.area() * 2
}

fn main() {
    let r = Rect(w: 3, h: 4)
    println(r.area())
    println(doubled(r))
}
```

```output
12
24
```

## This is a preview

Nazm {{VERSION}} is a public preview. You can learn it and build things with it today, but a later
release may still change the language, and a program you write now may need small changes. The promise to
keep programs working starts with 1.0. See [Versions and stability](stability.md).

- **It runs on** macOS (Apple Silicon and Intel), Windows (64-bit Intel and AMD) and Linux (64-bit ARM, and
  64-bit Intel and AMD, which is tested under emulation only). See the [support matrix](support.md).
- **The downloads are not signed yet.** [Install](install.md) says how to check them.
- **It is not a sandbox and not certified.** Nazm checks what a program says it does. It does not lock a
  program in while it runs, and it has no safety or security certificate.
- **It has limits.** [What Nazm cannot do yet](limitations.md) lists them.

## Licence

Nazm is free and open source, under Apache-2.0 WITH LLVM-exception. What you build with Nazm is yours: you do
not have to include a notice. See [Licence](licensing.md).

Next: [Install Nazm](install.md), or [start the first lesson](learn/index.md) in your browser.
