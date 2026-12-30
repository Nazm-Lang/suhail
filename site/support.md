# Support matrix

Where Nazm {{VERSION}} runs, and how well each platform has been tested.

## Computers

| Your computer | Download | How it was tested |
| --- | --- | --- |
| Mac with Apple Silicon | yes | on a real Mac |
| Mac with an Intel processor | yes | on an Apple Silicon Mac, under Rosetta 2 |
| Windows, 64-bit Intel or AMD | yes | on real Windows 10 PCs |
| Linux, 64-bit ARM | yes | in Linux containers; needs glibc 2.38 or newer |
| Linux, 64-bit Intel or AMD | yes | **under emulation only**, never on a real machine |

[Install](install.md) has the steps. No download is signed yet.

**Not supported:** Windows on ARM, Microsoft's own compiler (MSVC), 32-bit computers, and Linux that does not
use glibc.

## What Nazm needs

| To do this | You need |
| --- | --- |
| Check, format, or use the interpreter | nothing else |
| `nazm run`, `nazm build` | macOS: the Xcode Command Line Tools. Linux: `clang` and the C library's headers. Windows: llvm-mingw ([how](install.md)) |
| Use `https` in a program | OpenSSL 3 (on a Mac: `brew install openssl@3`) |
| Debug | `lldb` or `gdb` |

`nazm doctor` looks at your computer and says what is missing.

## Experimental platforms

You can build for these, but they may change or break, and there is no download for them.

| Platform | What works |
| --- | --- |
| WebAssembly with WASI | files, text and printing; no tasks and no network. Runs with wasmtime or Node |
| WebAssembly in a page | simple programs only: no lists, no text built while running |
| Small boards (ARM, RISC-V) | tested in the QEMU emulator, never on real hardware |
| Android | tested as a command-line program on Linux, never on a phone |
| iOS | builds, but has never been run |

Building for one of these can need that platform's own linker. Nazm says so, and `--objects DIR` writes the
parts for you to link.
