# Install Nazm

This page installs **Nazm {{VERSION}}**. It is a preview: the language can still change before 1.0.
To try Nazm without installing anything, use the [playground](/play/).

## macOS

```sh
brew install nazm-lang/tap/nazm
nazm --version
```

This works on Apple Silicon and Intel. Compiling also needs Apple's command-line tools. If you do not
have them, run `xcode-select --install`.

## Windows

1. Download [nazm-x86_64-pc-windows-gnu.tar.gz]({{DOWNLOAD}}/nazm-x86_64-pc-windows-gnu.tar.gz).
2. In PowerShell, in the folder you downloaded it to, unpack it into your home folder and put it on
   the path for this window:

   ```powershell
   tar -xzf nazm-x86_64-pc-windows-gnu.tar.gz -C $HOME
   $env:PATH = "$HOME\nazm-x86_64-pc-windows-gnu\bin;$env:PATH"
   nazm --version
   ```

3. `nazm run --interpret hello.nz` works straight away. To compile, Nazm also needs a free set of
   tools called llvm-mingw. Download the newest zip with `ucrt-x86_64` in its name from
   [its release page](https://github.com/mstorsjo/llvm-mingw/releases), then unpack it and put its `bin`
   folder on the path too. Use the name of the file you downloaded:

   ```powershell
   Expand-Archive llvm-mingw-20261006-ucrt-x86_64.zip -DestinationPath $HOME\nazm-tools
   $env:PATH = "$HOME\nazm-tools\llvm-mingw-20261006-ucrt-x86_64\bin;$env:PATH"
   nazm doctor
   ```

To keep both on the path, add the two `bin` folders to `Path` in *Edit environment variables for your
account*. The program is not signed yet, so Windows may ask you to confirm the first run.

## Linux

Install the C compiler Nazm links with, then unpack Nazm. For a 64-bit Intel or AMD computer:

```sh
sudo apt install clang libc6-dev        # Fedora: sudo dnf install clang glibc-devel
curl -LO {{DOWNLOAD}}/nazm-x86_64-unknown-linux-gnu.tar.gz
tar -xzf nazm-x86_64-unknown-linux-gnu.tar.gz -C "$HOME"
export PATH="$HOME/nazm-x86_64-unknown-linux-gnu/bin:$PATH"
nazm --version
```

For a 64-bit ARM computer, write `aarch64` in place of `x86_64`. Nazm needs glibc 2.38 or later
(Ubuntu 24.04, Debian 13, Fedora 39 or newer). The Intel and AMD version has been tested only under
emulation so far. To keep Nazm on the path, add the `export` line to `~/.profile`.

## Check that it works

`nazm doctor` says whether your computer has everything needed to compile, and what is missing. Then
save this as `hello.nz`:

```nazm
fn main() {
    println("Hello, Nazm!")
}
```

```output
Hello, Nazm!
```

```sh
nazm run hello.nz               # check it and run it
nazm build hello.nz -o hello    # make a program that runs on its own
./hello
```

{{KNOWN}}## Check the download

Every file's SHA-256 is in [SHA256SUMS]({{DOWNLOAD}}/SHA256SUMS), on the
[release page](https://github.com/Nazm-Lang/nazm/releases/tag/v{{VERSION}}). The files are not signed
yet. If you download the macOS archive in a browser instead of using Homebrew, macOS will hold it back. In the
unpacked folder, run `xattr -d com.apple.quarantine bin/nazm` once.

Next: [Learn Nazm step by step](learn/index.md)
