# 2. Values and names

`let` gives a value a name.

```nazm
fn main() {
    let apples = 4
    let price = 3
    println(apples * price)
}
```

```output
12
```

## Names that change

A name keeps its value unless you say it may change, with `let mut`:

```nazm
fn main() {
    let mut score = 10
    score = score + 5
    score += 1          // the same as score = score + 1
    println(score)
}
```

```output
16
```

Leave out `mut` and Nazm stops you. A value that changes when you did not expect it is a common
bug, so you have to ask for it:

```nazm,fails
fn main() {
    let score = 10
    score = 15
    println(score)
}
```

```output
error[N0310]: `score` is not mutable
  --> main.nz:3:5
  |
3 |     score = 15
  |     ^^^^^ `score` is not mutable
  = at 2:9: declared here
  = help: bindings are immutable unless written `let mut`
  = fix: make the binding mutable -> `mut score`
nazm: 1 error
```

## Text

Text goes between double quotes. Put `f` in front, and anything between `{` and `}` is worked out
and put into the text:

```nazm
fn main() {
    let name = "Rafi"
    let age = 12
    println(f"{name} is {age}, and will be {age + 1} next year")
    println(name.to_upper())
    println(name.len())
}
```

```output
Rafi is 12, and will be 13 next year
RAFI
4
```

## The basic kinds of value

| Kind | Example | |
| --- | --- | --- |
| `Int` | `42` | a whole number |
| `Bool` | `true` | yes or no |
| `Str` | `"hello"` | text |

Whole numbers are checked. If a sum does not fit, the program stops and says so; it never carries on
with a wrong number.

## Exercise

A film is 135 minutes long. Print it as `2 hours 15 minutes`. `/` divides and drops the remainder,
and `%` gives the remainder.

<details><summary>Show an answer</summary>

```nazm
fn main() {
    let film = 135
    println(f"{film / 60} hours {film % 60} minutes")
}
```

```output
2 hours 15 minutes
```

</details>

Next: [Making decisions](03-decisions.md)
