# 5. Lists and maps

A list keeps values in order. Counting starts at 0.

```nazm
fn main() {
    let fruit = ["mango", "banana", "lychee"]
    fruit.push("guava")
    println(fruit[0])
    println(fruit.len())
    for f in fruit.sort() {
        println(f)
    }
}
```

```output
mango
4
banana
guava
lychee
mango
```

An empty list needs its type written down, because there is nothing in it to tell from:
`let names: List[Str] = []`.

Ask for a place that is not there and the program stops with a clear message, instead of reading
something it should not:

```nazm,fails
fn main() {
    let v = [10, 20]
    println(v[5])
}
```

```output
nazm: error[N0405]: this index is outside the sequence (index 5, length 2) at main.nz:3:14
```

## Two names, one list

A list is shared, not copied. Both names here mean the same list:

```nazm
fn main() {
    let a = [1, 2]
    let b = a
    b.push(3)
    println(a.len())
}
```

```output
3
```

## Maps

A map finds a value by its key, the way a dictionary finds a meaning by its word:

```nazm
fn main() {
    let counts: Map[Str, Int] = {}
    for word in "the cat and the dog and the bird".split(" ") {
        counts[word] += 1        // a new key starts at 0
    }
    for e in counts.sort_by(|a, b| a.0 < b.0) {
        println(f"{e.0}: {e.1}")
    }
}
```

```output
and: 2
bird: 1
cat: 1
dog: 1
the: 3
```

`e.0` is the key and `e.1` is its value. `counts.at_or("fish", 0)` gives `0` when the key is not
there.

## Exercise

Add up the numbers in `[4, 8, 15, 16, 23, 42]`, and print the total and the largest.

<details><summary>Show an answer</summary>

```nazm
fn main() {
    let numbers = [4, 8, 15, 16, 23, 42]
    let mut total = 0
    let mut largest = numbers[0]
    for n in numbers {
        total += n
        if n > largest { largest = n }
    }
    println(f"total {total}, largest {largest}")
}
```

```output
total 108, largest 42
```

</details>

Next: [Your own types](06-types.md)
