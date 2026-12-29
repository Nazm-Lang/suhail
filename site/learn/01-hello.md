# 1. Hello, Nazm

This is a complete Nazm program. Press **Run**.

```nazm
fn main() {
    println("Hello, Nazm!")
}
```

```output
Hello, Nazm!
```

- `fn main()` is where every program starts.
- The lines between `{` and `}` are what it does.
- `println` prints a value and moves to the next line.

A program runs from top to bottom, one line at a time:

```nazm
fn main() {
    println("One")
    println("Two")
    println(1 + 2)   // text after // is a note for people
}
```

```output
One
Two
3
```

## When you make a mistake

Everyone does. Nazm checks the whole program before it runs, and tells you where the problem is and
often how to fix it. Here `printn` is a typing mistake:

```nazm,fails
fn main() {
    printn("Hello")
}
```

```output
error[N0201]: `printn` is not a function
  --> main.nz:2:5
  |
2 |     printn("Hello")
  |     ^^^^^^ `printn` is not a function
nazm: 1 error
```

Correct the name and run it again.

## Exercise

Print your name on one line, and the number of hours in a week on the next. Let Nazm do the
multiplication.

<details><summary>Show an answer</summary>

```nazm
fn main() {
    println("Amina")
    println(24 * 7)
}
```

```output
Amina
168
```

</details>

Next: [Values and names](02-values.md)
