// Nazm on nazm.dev: colours code, and runs it in the visitor's browser. No dependency, no tracking,
// and no program ever leaves the page.
(() => {
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
  const WORDS = 'as|break|const|continue|defer|else|ensures|enum|extern|fn|for|if|impl|in|let|match|mut|pub|requires|return|scope|spawn|static|struct|trait|use|while';
  const TOKEN = new RegExp(`(\\/\\/[^\\n]*)|(f?"(?:\\\\.|[^"\\\\\\n])*"?)|\\b(${WORDS})\\b|\\b(true|false|\\d[\\d_.]*)\\b|\\b([A-Z]\\w*)|\\b([a-z_]\\w*)(?=\\s*[(\\[]\\S*)`, 'g');
  const KIND = ['c', 's', 'k', 'n', 't', 'f'];
  const colour = code => {
    let out = '', at = 0;
    for (const m of code.matchAll(TOKEN)) {
      const k = m.slice(1).findIndex(x => x !== undefined);
      out += esc(code.slice(at, m.index)) + `<i class="${KIND[k]}">${esc(m[0])}</i>`;
      at = m.index + m[0].length;
    }
    return out + esc(code.slice(at)) + '\n';
  };

  let compiled;
  const load = () => compiled ||= (async () => {
    const get = () => fetch('/play/nazm-play.wasm').then(r => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r; });
    try { return await WebAssembly.compileStreaming(get()); }
    catch { return WebAssembly.compile(await (await get()).arrayBuffer()); }
  })().catch(e => { compiled = undefined; throw e; });

  // Run `source`; `out` is called with each piece of text. Resolves to the exit status.
  const LIMIT = 10;
  const start = (mode, source, stdin, out) => {
    let stop;
    const done = new Promise((resolve, reject) => {
      load().then(module => {
        const w = new Worker('/play/worker.js');
        const end = v => { clearTimeout(timer); w.terminate(); resolve(v); };
        const timer = setTimeout(() => { out(`\nStopped after ${LIMIT} seconds. Is there a loop that never ends?\n`, true); end(2); }, LIMIT * 1000);
        stop = () => { out('\nStopped.\n', true); end(2); };
        w.onmessage = ({ data }) => { if (data.out) out(data.out); if ('exit' in data) { if (data.err) out(data.err, true); end(data.exit); } };
        w.onerror = e => { out(e.message, true); end(2); };
        w.postMessage({ module, mode, source, stdin });
      }, reject);
    });
    return { done, stop: () => stop && stop() };
  };

  const el = (tag, cls, text) => { const e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
  const link = (code, stdin) => '/play/#' + new URLSearchParams(stdin ? { code, stdin } : { code });

  // An editor in place of `host`'s contents.
  const mount = (host, code, { stdin = '', full = false, output = '' } = {}) => {
    host.textContent = ''; host.classList.add('nz-box');
    const pad = el('div', 'nz-pad'), view = el('pre', 'nz-view'), text = el('textarea', 'nz-text');
    view.setAttribute('aria-hidden', 'true');
    Object.assign(text, { value: code, spellcheck: false, autocapitalize: 'off', autocomplete: 'off' });
    text.setAttribute('aria-label', 'Nazm program. Press Escape, then Tab, to leave the editor.');
    const paint = () => { view.innerHTML = colour(text.value); };
    let leave = false;
    text.addEventListener('input', paint);
    text.addEventListener('keydown', e => {
      if (e.key === 'Escape') { leave = true; return; }
      if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') { e.preventDefault(); go('run'); return; }
      if (e.key === 'Tab' && !leave && !e.shiftKey) { e.preventDefault(); text.setRangeText('    ', text.selectionStart, text.selectionEnd, 'end'); paint(); }
      else if (e.key === 'Enter') {
        e.preventDefault();
        const line = text.value.slice(0, text.selectionStart).split('\n').pop();
        text.setRangeText('\n' + line.match(/^ */)[0] + (/[{(\[]\s*$/.test(line) ? '    ' : ''), text.selectionStart, text.selectionEnd, 'end'); paint();
      }
      leave = false;
    });
    pad.append(view, text); paint();

    const bar = el('div', 'nz-bar'), run = el('button', 'nz-run', 'Run'), result = el('pre', 'nz-out');
    run.type = 'button'; run.title = 'Run (Ctrl or ⌘ + Enter)';
    result.setAttribute('role', 'status');
    if (output) result.textContent = output; else result.hidden = true;
    bar.append(run);
    let input;
    if (full) {
      for (const [mode, name] of [['check', 'Check'], ['fmt', 'Format']]) { const b = el('button', '', name); b.type = 'button'; b.onclick = () => go(mode); bar.append(b); }
      const share = el('button', '', 'Copy link'); share.type = 'button';
      share.onclick = async () => {
        history.replaceState(null, '', link(text.value, input.value));
        try { await navigator.clipboard.writeText(location.href); share.textContent = 'Copied'; } catch { share.textContent = 'Link is in the address bar'; }
        setTimeout(() => { share.textContent = 'Copy link'; }, 2000);
      };
      bar.append(share);
      const label = el('label', 'nz-in', 'Input for the program (optional)'); input = el('textarea'); input.rows = 3; input.value = stdin; label.append(input);
      host.append(pad, bar, result, label);
    } else {
      const reset = el('button', '', 'Reset'); reset.type = 'button'; reset.onclick = () => { text.value = code; paint(); result.hidden = true; };
      const open = el('a', '', 'Open in playground'); open.href = link(code, stdin); open.onclick = () => { open.href = link(text.value, stdin); };
      bar.append(reset, open); host.append(pad, bar, result);
    }
    let job;
    const go = async mode => {
      if (job) { job.stop(); return; }
      result.hidden = false; result.textContent = ''; result.className = 'nz-out nz-wait';
      if (!compiled) result.textContent = 'Loading Nazm (about 0.8 MB, once)…';
      let any = false, formatted = '';
      run.textContent = 'Stop';
      const say = (t, bad) => { if (!any) result.textContent = ''; any = true; if (mode === 'fmt' && !bad) { formatted += t; return; } const s = el('span', bad ? 'bad' : '', t); result.append(s); };
      try {
        job = start(mode, text.value, input ? input.value : stdin, say);
        const status = await job.done;
        if (mode === 'fmt' && status === 0) { if (formatted) { text.value = formatted; paint(); } result.textContent = 'Formatted.'; }
        else if (!any) result.textContent = status ? `Ended with status ${status}.` : 'Finished. The program printed nothing.';
      } catch (e) { result.textContent = `Nazm could not be loaded (${e.message}). Check your connection and try again.`; }
      job = undefined; run.textContent = 'Run'; result.className = 'nz-out';
    };
    run.onclick = () => go('run');
    return { set(c, i = '') { text.value = c; if (input) input.value = i; paint(); result.hidden = true; }, run: () => go('run') };
  };

  // Every Nazm block of a book page: coloured, and runnable when it is a whole program of one file.
  const pages = () => {
    for (const block of document.querySelectorAll('pre > code.nazm')) {
      const code = block.textContent.replace(/\n$/, ''), pre = block.parentElement;
      const whole = /\bfn main\b/.test(code) && !/^\s*use "(?!@std\/)/m.test(code) && !/extern "C"/.test(code);
      block.innerHTML = colour(code);
      if (!whole) continue;
      let after = pre.nextElementSibling, stdin = '';
      if (after && after.querySelector(':scope > code.input')) stdin = after.textContent;
      const box = () => { const host = el('div'); pre.replaceWith(host); return mount(host, code, { stdin }); };
      if (document.querySelector('main') && location.pathname.startsWith('/learn/')) { box(); continue; }
      const b = el('button', 'nz-run nz-small', 'Run'); b.type = 'button'; b.onclick = () => box().run();
      pre.classList.add('nz-static'); pre.append(b);
    }
    for (const code of document.querySelectorAll('pre > code.output')) code.parentElement.dataset.label = 'It prints';
    for (const code of document.querySelectorAll('pre > code.input')) code.parentElement.dataset.label = 'Its input';
  };

  // What scrolls must be reachable from the keyboard, and the book's contents button is a <label>.
  const keyboard = () => {
    for (const e of document.querySelectorAll('pre, pre > code, .table-wrapper, .nz-out')) {
      if (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) e.tabIndex = 0;
    }
  };
  const contents = document.getElementById('mdbook-sidebar-toggle');
  if (contents) contents.addEventListener('keydown', e => {
    if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); contents.click(); }
  });
  addEventListener('load', keyboard); addEventListener('resize', keyboard);

  window.Nazm = { mount, colour };
  pages();
})();
