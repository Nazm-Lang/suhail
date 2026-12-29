#!/usr/bin/env bash
# Build bin/nazm-play.wasm: Nazm's checker, formatter and interpreter for the browser, from the
# compiler repository's source at a ref. The source is read through `git archive` and patched in a
# scratch directory (browser.patch: one thread, no processes); the repository is never touched.
#   play/build.sh REF       needs rustup's wasm32-wasip1 target for the repository's toolchain
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
[[ -f "$here/../deploy.env" ]] && source "$here/../deploy.env"
REPO="${REPO:-../nazm}"
sha=$(git -C "$REPO" rev-parse "$1^{commit}")
work="$here/../build/play"
rm -rf "$work" && mkdir -p "$work/nazm" "$work/play" "$here/../bin"
git -C "$REPO" archive "$sha" crates compiler library docs Cargo.toml Cargo.lock rust-toolchain.toml xtask | tar -x -C "$work/nazm"
patch -s -p1 -d "$work/nazm" < "$here/browser.patch"
cp "$here/Cargo.toml" "$here/main.rs" "$work/nazm/rust-toolchain.toml" "$work/nazm/Cargo.lock" "$work/play/"
cd "$work/play"
CARGO_TARGET_DIR="$here/../bin/play-target" RUSTFLAGS="-Clink-arg=-zstack-size=67108864" \
  cargo build -q --release --target wasm32-wasip1 2>&1 | grep -A8 '^error' && exit 1
cp "$here/../bin/play-target/wasm32-wasip1/release/nazm-play.wasm" "$here/../bin/nazm-play.wasm"
echo "$sha $(cat "$here"/{browser.patch,main.rs,Cargo.toml} | shasum -a 256 | cut -c1-16)" > "$here/../bin/nazm-play.from"
ls -la "$here/../bin/nazm-play.wasm"
