// Runs Nazm's own checker and interpreter (WebAssembly, WASI preview 1) off the page's thread.
// The program has a clock, random bytes, its input and its output: no files and no network.
const enc = new TextEncoder();
onmessage = async ({ data: { module, mode, source, stdin } }) => {
  const args = ['nazm', mode, source].map(s => enc.encode(s + '\0'));
  const input = enc.encode(stdin || '');
  let mem, at = 0, sent = 0, err = '';
  const utf = [new TextDecoder(), new TextDecoder()];
  const view = () => new DataView(mem.buffer);
  const bytes = (p, n) => new Uint8Array(mem.buffer, p, n);
  class Exit { constructor(code) { this.code = code; } }
  const real = {
    args_sizes_get(n, size) { view().setUint32(n, args.length, true); view().setUint32(size, args.reduce((a, b) => a + b.length, 0), true); return 0; },
    args_get(ptrs, buf) { for (const a of args) { view().setUint32(ptrs, buf, true); bytes(buf, a.length).set(a); ptrs += 4; buf += a.length; } return 0; },
    environ_sizes_get(n, size) { view().setUint32(n, 0, true); view().setUint32(size, 0, true); return 0; },
    environ_get: () => 0,
    clock_time_get(id, _, out) { view().setBigUint64(out, BigInt(Math.round((id === 0 ? Date.now() : performance.now()) * 1e6)), true); return 0; },
    random_get(p, n) { for (let i = 0; i < n; i += 65536) crypto.getRandomValues(bytes(p + i, Math.min(65536, n - i))); return 0; },
    fd_fdstat_get(fd, p) { if (fd > 2) return 8; bytes(p, 24).fill(0); view().setUint8(p, 2); view().setBigUint64(p + 8, 0xffffffffn, true); return 0; },
    fd_prestat_get: () => 8,
    fd_read(fd, iov, n, out) {
      if (fd !== 0) return 8;
      let got = 0;
      for (let i = 0; i < n; i++) {
        const p = view().getUint32(iov + i * 8, true), len = view().getUint32(iov + i * 8 + 4, true);
        const part = input.subarray(at, at + len);
        bytes(p, part.length).set(part); at += part.length; got += part.length;
      }
      view().setUint32(out, got, true); return 0;
    },
    fd_write(fd, iov, n, out) {
      if (fd !== 1 && fd !== 2) return 8;
      let wrote = 0, text = '';
      for (let i = 0; i < n; i++) {
        const p = view().getUint32(iov + i * 8, true), len = view().getUint32(iov + i * 8 + 4, true);
        text += utf[fd - 1].decode(bytes(p, len), { stream: true }); wrote += len;
      }
      view().setUint32(out, wrote, true);
      if (fd === 2) err += text;
      else if ((sent += text.length) < 200000) postMessage({ out: text });
      else { postMessage({ out: '\n… output stopped: too much to show here.\n' }); throw new Exit(2); }
      return 0;
    },
    proc_exit(code) { throw new Exit(code); },
  };
  // Anything else a program may ask for (files, sockets) is answered "not supported".
  const wasi = {};
  for (const i of WebAssembly.Module.imports(module)) wasi[i.name] = real[i.name] || (() => 58);
  let code = 0;
  try {
    const instance = await WebAssembly.instantiate(module, { wasi_snapshot_preview1: wasi });
    mem = instance.exports.memory;
    instance.exports._start();
  } catch (e) {
    code = 2;
    if (e instanceof Exit) code = e.code;
    else if (err.includes('condvar wait')) err = 'This program has tasks that wait for each other while they run. The browser runs one task at a time,\nso it cannot finish here. Install Nazm to run it.\n';
    else if (e instanceof RangeError) err += 'The program called functions too deeply for the browser. Is there a recursion that never ends?\n';
    else err += 'The browser could not run this program: ' + e.message + '\n';
  }
  postMessage({ err, exit: code });
};
