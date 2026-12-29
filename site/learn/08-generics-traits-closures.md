# 8. Generics, traits and closures

## Closures: a function as a value

A closure is a small function without a name. `|n: Int| n * n` takes `n` and gives `n * n`:

```nazm
fn twice(f: fn(Int) -> Int, x: Int) -> Int {
    f(f(x))
}

fn main() {
    let step = 5
    println(twice(|n| n + step, 10))
    println(twice(|n| n * n, 3))
}
```

```output
20
81
```

A closure can use names from around it, as the first one uses `step`.

## Generics: one function, many types

`[T]` means "for any type". This function works on a list of anything, as long as you say which of
two is better:

```nazm
fn best[T](xs: List[T], better: fn(T, T) -> Bool) -> Option[T] {
    if xs.len() == 0 { return None }
    let mut top = xs[0]
    for x in xs {
        if better(x, top) { top = x }
    }
    Some(top)
}

fn main() {
    if let Some(n) = best([4, 9, 2], |a, b| a > b) { println(n) }
    if let Some(w) = best(["fig", "banana", "kiwi"], |a, b| a.len() > b.len()) { println(w) }
}
```

```output
9
banana
```

## Traits: what a type can do

A trait names something several types can do. `impl` says how one of them does it:

```nazm
trait Speak {
    fn speak(self: Self) -> Str;
}

struct Cat { name: Str }
struct Robot { id: Int }

impl Speak for Cat {
    fn speak(self: Cat) -> Str { f"{self.name} says miaow" }
}

impl Speak for Robot {
    fn speak(self: Robot) -> Str { f"unit {self.id} says beep" }
}

fn introduce[T: Speak](x: T) {
    println(x.speak())
}

fn main() {
    introduce(Cat(name: "Mimi"))
    introduce(Robot(id: 7))
}
```

```output
Mimi says miaow
unit 7 says beep
```

`[T: Speak]` means "any type that can `speak`". Nazm works out which one is meant before the program
runs, so there is no cost when it does.

## Exercise

Write `count(xs, wanted)`, which counts the items a closure says yes to, for a list of any type.

<details><summary>Show an answer</summary>

```nazm
fn count[T](xs: List[T], wanted: fn(T) -> Bool) -> Int {
    let mut n = 0
    for x in xs {
        if wanted(x) { n += 1 }
    }
    n
}

fn main() {
    println(count([1, 2, 3, 4, 5], |x| x > 2))
    println(count(["a", "bb", "cc"], |s| s.len() == 2))
}
```

```output
3
2
```

</details>

Next: [What a program may touch](09-authority.md)
