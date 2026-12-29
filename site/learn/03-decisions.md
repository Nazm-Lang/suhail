# 3. Making decisions

`if` chooses what to do:

```nazm
fn main() {
    let marks = 72
    if marks >= 80 {
        println("Excellent")
    } else if marks >= 50 {
        println("Passed")
    } else {
        println("Try again")
    }
}
```

```output
Passed
```

Compare with `==` (equal), `!=` (not equal), `<`, `<=`, `>` and `>=`. Join conditions with `&&`
(and), `||` (or), and turn one around with `!` (not).

`if` can also give a value:

```nazm
fn main() {
    let n = 7
    let kind = if n % 2 == 0 { "even" } else { "odd" }
    println(f"{n} is {kind}")
}
```

```output
7 is odd
```

## Repeating

`for` repeats for each number in a range. `1..4` starts at 1 and stops *before* 4:

```nazm
fn main() {
    for i in 1..4 {
        println(f"{i} times 5 is {i * 5}")
    }
}
```

```output
1 times 5 is 5
2 times 5 is 10
3 times 5 is 15
```

`while` repeats as long as something is true:

```nazm
fn main() {
    let mut money = 100
    let mut years = 0
    while money < 200 {
        money += money / 10
        years += 1
    }
    println(f"{years} years to reach {money}")
}
```

```output
8 years to reach 212
```

`break` leaves a loop early, and `continue` goes straight to its next turn.

## Exercise

Print the numbers from 1 to 15. For a multiple of 3 print `Fizz`, for a multiple of 5 print `Buzz`,
and for a multiple of both print `FizzBuzz`.

<details><summary>Show an answer</summary>

```nazm
fn main() {
    for i in 1..16 {
        if i % 15 == 0 {
            println("FizzBuzz")
        } else if i % 3 == 0 {
            println("Fizz")
        } else if i % 5 == 0 {
            println("Buzz")
        } else {
            println(i)
        }
    }
}
```

```output
1
2
Fizz
4
Buzz
Fizz
7
8
Fizz
Buzz
11
Fizz
13
14
FizzBuzz
```

</details>

Next: [Functions](04-functions.md)
