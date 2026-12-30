# How Nazm lowers the cost of AI coding

An AI assistant is paid for by the amount it reads and writes. Nazm helps it read less and get the
program right in fewer tries. Shorter code is not the trick.

## What a token is

AI models do not read letters or words. They read **tokens**, small pieces of text. A short word is
often one token, and a long word is a few. You pay for every token the model reads and every token it
writes, so tokens are the bill.

When an assistant works on a program, much of the bill is not the finished code. It is:

- reading whole files to find one small part,
- guessing a name that does not exist, reading the error, and trying again,
- writing helper code that the language could have given it,
- changing the layout of code that was already right.

## Why not just make the code shorter?

It sounds right, but tests on real work do not support it. In
[one study](https://arxiv.org/html/2607.22807v1) of 2,000 runs, OCaml, a very compact language, used
1.3 to 1.7 times as many output tokens as Python. The tries cost more than the letters saved.

So Nazm keeps words you can read, and works on the waste.

## What Nazm does about it

### An error says what to write

Here an assistant writes a loop the way JavaScript or C does. Press Run:

```nazm,fails
fn main() {
    for (let i = 0; i < 3; i++) {
        println(i)
    }
}
```

```output
error[N0100]: a `for` loop is written `for NAME in …`, not with a counter, a test and a step
  --> main.nz:2:10
  |
2 |     for (let i = 0; i < 3; i++) {
  |          ^^^ not a Nazm `for` loop
  = help: count with `for i in 0..6 { … }` or visit a sequence with `for x in items { … }`; to step by hand, use `while` and write `i += 1` (there is no `i++`)
nazm: 1 error
```

The `help` line shows how to write it in Nazm, so the next try can be correct. Without it, the
assistant has to search or guess again, and each guess costs tokens.

### Mistakes show up before the program runs

Nazm checks the whole program first. Here a case was forgotten, and Nazm names it:

```nazm,fails
enum Payment {
    Paid,
    Failed,
    Refunded,
}

fn message(p: Payment) -> Str {
    match p {
        Paid => "Thank you"
        Failed => "Please try again"
    }
}

fn main() {
    println(message(Refunded))
}
```

```output
error[N0343]: this `match` does not cover `Refunded`
  --> main.nz:8:5
  |
8 |     match p {
  |     ^^^^^^^^^ this `match` does not cover `Refunded`
  = at 1:6: declared here
  = help: an enum is closed, so every variant of `Payment` gets an arm — or a `_` covers the rest, which gives up being told when a variant is added
nazm: 1 error
```

One short message now is cheaper than a wrong result later and a long search for the reason.

### The common jobs are built in

Counting words and showing the most common ones needs no helper code:

```nazm
fn main() {
    let counts: Map[Str, Int] = {}
    for word in "the cat saw the dog and the dog ran".split(" ") {
        counts[word] += 1
    }
    for e in counts.top(2) {
        println(f"{e.0} {e.1}")
    }
}
```

```output
the 3
dog 2
```

### The assistant can ask for one part

| Instead of reading | It can read | How |
| --- | --- | --- |
| the whole guide | [one page](quick-reference.md) with the everyday language | give the assistant that page |
| a whole manual | the one section it needs | `nazm docs --index`, then `nazm docs --section spec:returns` |
| every file, to understand one function | that function, what it uses and what uses it | `nazm context`, or the [server for AI tools](mcp.md) |

### One layout for everyone

`nazm fmt` lays out every program the same way. There is no style to discuss, and no tokens go into
moving spaces.

## What we measured

We gave one AI model eight questions about Nazm's own source code. Each question was asked in two
ways: with the whole files, and with only the parts that matter, chosen by a Nazm tool. These are the
tokens the model had to read for five of them:

<div class="bars" role="group" aria-label="Tokens read for each question, with whole files and with only the parts that matter">
<h4>Understand a function</h4>
<p><span>Whole files</span><i style="--v:0.9985"></i><b>111,398</b></p>
<p class="nz"><span>Only the parts</span><i style="--v:0.0698"></i><b>7,791</b></p>
<h4>Plan a change</h4>
<p><span>Whole files</span><i style="--v:1.0000"></i><b>111,568</b></p>
<p class="nz"><span>Only the parts</span><i style="--v:0.0310"></i><b>3,454</b></p>
<h4>Look up a rule of the language</h4>
<p><span>Whole files</span><i style="--v:0.3398"></i><b>37,914</b></p>
<p class="nz"><span>Only the parts</span><i style="--v:0.0172"></i><b>1,916</b></p>
<h4>Find the tests for a change</h4>
<p><span>Whole files</span><i style="--v:0.1442"></i><b>16,090</b></p>
<p class="nz"><span>Only the parts</span><i style="--v:0.0223"></i><b>2,486</b></p>
<h4>Explain one error in a tiny program</h4>
<p><span>Whole files</span><i style="--v:0.0067"></i><b>744</b></p>
<p class="nz"><span>Only the parts</span><i style="--v:0.0123"></i><b>1,367</b></p>
</div>

Over all eight questions:

| | Whole files | Only the parts |
| --- | --- | --- |
| Tokens read | 100% | **6%** |
| Cost | 100% | **5%** |
| Answers completely right | 6 of 16 | **12 of 16** |

Over the whole test, the model read far less and got twice as many answers completely right.

*Measured on 29 September 2026 with Claude Haiku 4.5, two tries for each question. The
[full results](https://github.com/Nazm-Lang/nazm/blob/main/tools/agent-bench/results/n35-v1-claude-code-haiku-4-5.md)
are public.*

## What is not better yet

- **Small programs still cost more in Nazm than in Python.** AI models have seen a great deal of Python
  and very little Nazm, so an assistant has to read our one page first. In a small early trial of our own,
  that page was most of the extra cost.
- **Very small questions gain nothing.** In the last pair above, the whole program was so short that
  choosing parts of it cost more.
- **Some errors still say only what is wrong,** not what to write instead.
- **Fewer tokens is not always a better answer.** On one of the eight questions the short version made
  the model add claims that were wrong.
- **The tool behind these numbers works only on Nazm's own source code today.** For your project,
  `nazm context` answers for one function or type at a time, and we have not measured its saving.
- **This was one model and eight questions.** A larger test, on bigger programs and against other
  languages, is still to be done.

## Try it with your assistant

1. [Install Nazm](install.md).
2. Give your assistant the [quick reference](quick-reference.md).
3. Ask it to run `nazm check` after every change, and to read the help line of each error.
