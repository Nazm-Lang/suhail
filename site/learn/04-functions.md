# 4. Functions

A function is a piece of work with a name. You say what goes in and what comes out:

```nazm
fn area(width: Int, height: Int) -> Int {
    width * height
}

fn main() {
    println(area(3, 4))
    println(area(10, 10))
}
```

```output
12
100
```

- `width: Int` is an input and its type.
- `-> Int` is the type of the answer.
- The last line, `width * height`, is the answer. You do not need to write `return`.

`return` is there for leaving early:

```nazm
fn is_prime(n: Int) -> Bool {
    if n < 2 { return false }
    let mut d = 2
    while d * d <= n {
        if n % d == 0 { return false }
        d += 1
    }
    true
}

fn main() {
    for n in 1..20 {
        if is_prime(n) { print(f"{n} ") }
    }
    println("")
}
```

```output
2 3 5 7 11 13 17 19 
```

`print` is `println` without the new line.

## Types catch mistakes early

If you pass text where a number is needed, the program does not start:

```nazm,fails
fn double(n: Int) -> Int { n * 2 }

fn main() {
    println(double("four"))
}
```

```output
error[N0300]: argument 1 of `double` is `Int`, but this is `Str`
  --> main.nz:4:20
  |
4 |     println(double("four"))
  |                    ^^^^^^ argument 1 of `double` is `Int`, but this is `Str`
nazm: 1 error
```

## A promise you can check

`requires` says what must be true before a function runs:

```nazm,fails
fn share(sweets: Int, children: Int) -> Int
    requires children > 0
{
    sweets / children
}

fn main() {
    println(share(12, 4))
    println(share(12, 0))
}
```

```output
error[N0615]: this call breaks its callee's precondition
  --> main.nz:9:13
  |
9 |     println(share(12, 0))
  |             ^^^^^ this call breaks its callee's precondition
  = at 2:14: false for these arguments
  = help: with these literal arguments the call fails every time it runs (`N0410`)
nazm: 1 error
```

The second call breaks the promise. Nazm can already see that here, so the program does not even
start. When it cannot know in advance, it checks as the program runs and stops at the bad call.

## Exercise

Write `biggest(a, b, c)`, which gives the largest of three numbers.

<details><summary>Show an answer</summary>

```nazm
fn bigger(a: Int, b: Int) -> Int {
    if a > b { a } else { b }
}

fn biggest(a: Int, b: Int, c: Int) -> Int {
    bigger(a, bigger(b, c))
}

fn main() {
    println(biggest(4, 19, 7))
}
```

```output
19
```

</details>

Next: [Lists and maps](05-lists-and-maps.md)
