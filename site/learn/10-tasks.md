# 10. Doing several things at once

A computer has several processor cores. Tasks let a program use them together. Starting one needs a
`SpawnCap`, for the same reason reading a file needs an `IoCap`.

```nazm
fn add_up(from: Int, to: Int, results: Chan[Int]) {
    let mut sum = 0
    for i in from..to {
        sum += i
    }
    results.send_of(sum)
}

fn main(tasks: SpawnCap) {
    let results = chan_new_of[Int](2)
    scope {
        spawn add_up(0, 500, results)
        spawn add_up(500, 1001, results)
    }
    let sums: List[Int] = []
    results.recv_of(sums)
    results.recv_of(sums)
    println(sums[0] + sums[1])
}
```

```output
500500
```

- `spawn` starts a task.
- `scope { … }` waits: nothing after it runs until every task inside has finished. No task is ever
  left behind.
- A channel, `Chan[Int]`, carries values between tasks. This one has room for 2.
- `results.recv_of(sums)` takes one value out of the channel and adds it to `sums`.

The two tasks may finish in either order. Adding their results gives the same answer both ways, so
the output is always the same.

> In your browser, tasks run one after another. On your computer, the installed Nazm runs them on
> several cores.

## Exercise

Use three tasks to count the primes below 3000, one task for each thousand.

<details><summary>Show an answer</summary>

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

fn count(from: Int, results: Chan[Int]) {
    let mut n = 0
    for i in from..from + 1000 {
        if is_prime(i) { n += 1 }
    }
    results.send_of(n)
}

fn main(tasks: SpawnCap) {
    let results = chan_new_of[Int](3)
    scope {
        spawn count(0, results)
        spawn count(1000, results)
        spawn count(2000, results)
    }
    let found: List[Int] = []
    for i in 0..3 { results.recv_of(found) }
    println(found[0] + found[1] + found[2])
}
```

```output
430
```

</details>

## Where next

You know enough to write real programs.

- [Install Nazm](../install.md) and build a program that runs on its own.
- [Getting started](../getting-started.md) covers testing, formatting, several files and packages.
- [Quick reference](../quick-reference.md) is one page to keep open while you write.
- [Language guide](../guide.md) explains each idea in depth.
