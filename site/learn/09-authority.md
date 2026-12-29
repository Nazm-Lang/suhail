# 9. What a program may touch

In most languages any function, in any library, can quietly read your files or use the network. In
Nazm it cannot do so unnoticed: a function needs to be **handed** the right to do it.

That right is an ordinary value. `main` receives it and passes it on. Reading input needs an
`IoCap`:

```nazm
use "@std/io"

fn main(io: IoCap) {
    let mut total = 0
    for line in io_stdin_lines(io).unwrap_or([]) {
        total += line.parse_int().unwrap_or(0)
    }
    println(f"total: {total}")
}
```

```input
10
20
12
```

```output
total: 42
```

(On this page the input is already filled in. Open the program in the playground to change it.)

Printing is so common that `main` may always do it. Anything else has to be written down:

```nazm,fails
fn main() {
    let secret = read_file("passwords.txt")
    println(secret)
}
```

```output
error[N0369]: the built-in `read_file` requires `IoCap` authority, and `main` holds no `IoCap` here
  --> main.nz:2:18
  |
2 |     let secret = read_file("passwords.txt")
  |                  ^^^^^^^^^ `read_file` is authorised by an `IoCap`
  = help: authority is a value: give `main` an `IoCap` parameter and have each caller pass one. The only source of one is `main`'s parameters
nazm: 1 error
```

So one line, `fn main(io: IoCap)`, already tells you what a program may do. `nazm build` prints it
too, before you run anything.

## A function that promises to touch nothing

`! {}` after the result type promises that a function only computes. The checker holds it to that:

```nazm
fn tax(price: Int) -> Int ! {} {
    price * 15 / 100
}

fn main() {
    println(tax(200))
}
```

```output
30
```

This is checked when the program is compiled. It is not a sandbox: it does not stop a program you
chose to give the right to.

## Exercise

Read lines from the input and print only those longer than 4 letters.

<details><summary>Show an answer</summary>

```nazm
use "@std/io"

fn main(io: IoCap) {
    for line in io_stdin_lines(io).unwrap_or([]) {
        if line.len() > 4 { println(line) }
    }
}
```

```input
sun
planet
star
galaxy
```

```output
planet
galaxy
```

</details>

Next: [Doing several things at once](10-tasks.md)
