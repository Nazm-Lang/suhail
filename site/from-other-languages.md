# Coming from Python, Go or Rust

What carries over, what is different, and the same small program to compare. The program counts words
and prints the most common ones:

```nazm
fn main() {
    let counts: Map[Str, Int] = {}
    for word in "the cat saw the dog and the dog ran".split(" ") {
        counts[word] += 1
    }
    for e in counts.top(2) {
        println(f"{e.0} {e.1}")
    }
}
```

```output
the 3
dog 2
```

## From Python

| Python | Nazm |
| --- | --- |
| `def add(a, b):` | `fn add(a: Int, b: Int) -> Int { … }`: function types are written |
| `x = 5` | `let x = 5`, or `let mut x = 5` if it will change |
| indentation | `{` and `}` |
| `f"{name}"` | `f"{name}"` |
| `[1, 2, 3]`, `xs.append(4)` | `[1, 2, 3]`, `xs.push(4)` |
| `len(xs)` | `xs.len()` |
| `for i in range(3):` | `for i in 0..3 { … }` |
| `{}` | `let m: Map[Str, Int] = {}` |
| `None` | `Option`: `Some(x)` or `None` |
| `raise`, `try` | `Result`: `Ok(x)` or `Err(why)`, and `?` to pass it on |
| `int(s)` | `s.parse_int()`, a `Result` |

**Different:** types are checked before the program runs, and `nazm build` makes a program that needs
nothing installed. An `Int` is 64-bit and stops the program if it overflows; it does not grow. There
is no package index like PyPI yet.

## From Go

| Go | Nazm |
| --- | --- |
| `func add(a, b int) int` | `fn add(a: Int, b: Int) -> Int` |
| `x := 5` | `let x = 5` (cannot change) or `let mut x = 5` |
| `if err != nil { return err }` | `?` |
| `nil` | no such value: `Option` |
| `go f()` with a `WaitGroup` | `scope { spawn f() }`, which waits by itself |
| `make(chan int, 2)` | `chan_new_of[Int](2)` |
| `switch` | `match`, which must cover every case |
| `interface` | `trait`, implemented by name with `impl` |

**Different:** a task cannot outlive its `scope`. A function must be handed the right to use files, the
network or tasks. There is no garbage collector: memory is freed when the last use of it ends.

## From Rust

| Rust | Nazm |
| --- | --- |
| `fn add(a: i64, b: i64) -> i64` | `fn add(a: Int, b: Int) -> Int` |
| `Vec<T>`, `String` | `List[T]`, `Str` |
| `&T`, `&mut T`, lifetimes | none: you pass the value |
| `Point { x: 1, y: 2 }` | `Point(x: 1, y: 2)` |
| `Option`, `Result`, `?`, `match` | the same ideas |
| `println!("{x}")` | `println(f"{x}")` |
| `trait`, `impl`, `<T: Trait>` | `trait`, `impl`, `[T: Trait]` |
| `thread::scope` | `scope { spawn … }` |

**Different:** a list is a shared handle, so `let b = a` gives a second name for the same list and
nothing is moved. There are no lifetimes and no borrow checker. Integer overflow stops the program in
every build. There are no macros and no trait objects.

## Is it fast?

It is compiled to native code. The [performance page](performance.md) compares it with 17 other
languages, including where it is behind.

Next: the [quick reference](quick-reference.md), or the [lessons](learn/index.md) if you prefer to go
step by step.
