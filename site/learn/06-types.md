# 6. Your own types

## A record: things that belong together

```nazm
struct Book {
    title: Str,
    pages: Int,
}

fn main() {
    let b = Book(title: "The Hobbit", pages: 310)
    println(f"{b.title} has {b.pages} pages")
}
```

```output
The Hobbit has 310 pages
```

## An enum: one of several things

A shape is a circle *or* a rectangle, never both. Each choice can carry its own values:

```nazm
enum Shape {
    Circle(radius: Int),
    Rect(width: Int, height: Int),
}

fn area(s: Shape) -> Int {
    match s {
        Circle(r) => 3 * r * r
        Rect(w, h) => w * h
    }
}

fn main() {
    println(area(Circle(2)))
    println(area(Rect(3, 4)))
}
```

```output
12
12
```

`match` looks at which one it is and takes the values out.

## Nothing is forgotten

Leave a choice out and the program does not start. When you add a new shape later, Nazm shows you
every place that has to know about it:

```nazm,fails
enum Light {
    Red,
    Amber,
    Green,
}

fn go(l: Light) -> Bool {
    match l {
        Red => false
        Green => true
    }
}

fn main() {
    println(go(Amber))
}
```

```output
error[N0343]: this `match` does not cover `Amber`
  --> main.nz:8:5
  |
8 |     match l {
  |     ^^^^^^^^^ this `match` does not cover `Amber`
  = at 1:6: declared here
  = help: an enum is closed, so every variant of `Light` gets an arm — or a `_` covers the rest, which gives up being told when a variant is added
nazm: 1 error
```

## Exercise

A payment is `Cash` or `Card` with a fee. Write `cost(price, payment)`, which adds the fee when there
is one.

<details><summary>Show an answer</summary>

```nazm
enum Payment {
    Cash,
    Card(fee: Int),
}

fn cost(price: Int, p: Payment) -> Int {
    match p {
        Cash => price
        Card(fee) => price + fee
    }
}

fn main() {
    println(cost(100, Cash))
    println(cost(100, Card(3)))
}
```

```output
100
103
```

</details>

Next: [When things go wrong](07-errors.md)
