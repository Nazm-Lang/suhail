# 7. When things go wrong

Some work can fail: the text may not be a number, the file may be missing. In Nazm a function that
can fail says so in its type, so you always know.

## Maybe a value: `Option`

`Option[Int]` is either `Some(value)` or `None`:

```nazm
fn first_even(xs: List[Int]) -> Option[Int] {
    for x in xs {
        if x % 2 == 0 { return Some(x) }
    }
    None
}

fn main() {
    match first_even([3, 8, 5]) {
        Some(n) => println(f"found {n}")
        None => println("no even number")
    }
    println(first_even([1, 3]).unwrap_or(0))
}
```

```output
found 8
0
```

There is no `null` in Nazm, so you cannot forget to check for it.

## Success or a reason: `Result`

`Result` is `Ok(value)` or `Err(reason)`:

```nazm
fn age_from(text: Str) -> Result[Int, Str] {
    let n = text.parse_int().unwrap_or(-1)
    if n < 0 { return Err(f"'{text}' is not an age") }
    Ok(n)
}

fn main() {
    for text in ["12", "twelve"] {
        match age_from(text) {
            Ok(n) => println(f"next year: {n + 1}")
            Err(why) => println(why)
        }
    }
}
```

```output
next year: 13
'twelve' is not an age
```

## Passing a failure on: `?`

Often a function cannot fix a failure and should hand it back. `?` does that. It gives you the value
when there is one, and returns the `Err` at once when there is not:

```nazm
fn half(n: Int) -> Result[Int, Str] {
    if n % 2 == 0 { Ok(n / 2) } else { Err(f"{n} is odd") }
}

fn quarter(n: Int) -> Result[Int, Str] {
    let h = half(n)?
    half(h)
}

fn main() {
    println(quarter(12).unwrap_or(0))
    match quarter(6) {
        Ok(n) => println(n)
        Err(why) => println(why)
    }
}
```

```output
3
3 is odd
```

## Exercise

Write `divide(a, b)`, which gives an `Err` when `b` is 0 instead of stopping the program.

<details><summary>Show an answer</summary>

```nazm
fn divide(a: Int, b: Int) -> Result[Int, Str] {
    if b == 0 { return Err("cannot divide by zero") }
    Ok(a / b)
}

fn main() {
    for b in [4, 0] {
        match divide(20, b) {
            Ok(n) => println(n)
            Err(why) => println(why)
        }
    }
}
```

```output
5
cannot divide by zero
```

</details>

Next: [Generics, traits and closures](08-generics-traits-closures.md)
