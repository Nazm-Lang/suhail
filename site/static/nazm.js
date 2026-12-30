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
        if (/error\[N0(407|392)\]/.test(result.textContent)) result.append(el('span', 'nz-here', '\nA web browser has no files or devices for this program. Run it on your own computer.\n'));
      } catch (e) { result.textContent = `Nazm could not be loaded (${e.message}). Check your connection and try again.`; }
      job = undefined; run.textContent = 'Run'; result.className = 'nz-out';
    };
    run.onclick = () => go('run');
    return { set(c, i = '') { text.value = c; if (input) input.value = i; paint(); result.hidden = true; }, run: () => go('run') };
  };

  // A bar of buttons under a code block that is only shown.
  const barred = pre => {
    let host = pre.parentElement;
    if (!host.classList.contains('code')) { host = el('div', 'code'); pre.replaceWith(host); host.append(pre, el('div', 'nz-bar')); }
    return host.lastElementChild;
  };
  const button = (text, act, cls = '') => { const b = el('button', cls, text); b.type = 'button'; b.onclick = act; return b; };

  // Every code block of a page: Nazm is coloured, and runnable when it is a whole program of one file.
  const pages = () => {
    for (const block of document.querySelectorAll('.doc pre > code.nazm')) {
      const code = block.textContent.replace(/\n$/, ''), pre = block.parentElement;
      const whole = /\bfn main\b/.test(code) && !/^\s*use "(?!@std\/)/m.test(code) && !/extern "C"/.test(code);
      block.innerHTML = colour(code);
      if (!whole) continue;
      let after = pre.nextElementSibling, stdin = '';
      if (after && after.querySelector(':scope > code.input')) stdin = after.textContent;
      const box = () => { const host = el('div'); (pre.closest('.code') || pre).replaceWith(host); return mount(host, code, { stdin }); };
      if (location.pathname.startsWith('/learn/')) box(); else barred(pre).append(button('Run', () => box().run(), 'nz-run'));
    }
    for (const code of document.querySelectorAll('.doc pre > code.output')) code.parentElement.dataset.label = 'It prints';
    for (const code of document.querySelectorAll('.doc pre > code.input')) code.parentElement.dataset.label = 'Its input';
    if (navigator.clipboard) for (const code of document.querySelectorAll('.doc pre > .language-sh, .doc pre > .language-powershell, .doc pre > .language-toml, .doc pre > .language-json')) {
      const b = button('Copy', async () => { await navigator.clipboard.writeText(code.textContent.trimEnd()); b.textContent = 'Copied'; setTimeout(() => { b.textContent = 'Copy'; }, 1500); });
      barred(code.parentElement).append(b);
    }
  };

  // The contents list: opened by a button on a phone, and scrolled to this page beside the text.
  const side = document.getElementById('side'), more = document.querySelector('.nz-more');
  if (side) {
    more.onclick = () => { const open = side.classList.toggle('open'); more.setAttribute('aria-expanded', open); if (open) document.getElementById('find').focus(); };
    const here = side.querySelector('[aria-current]');
    const scroller = document.getElementById('list');
    if (here && scroller.scrollHeight > scroller.clientHeight) scroller.scrollTop = here.getBoundingClientRect().top - scroller.getBoundingClientRect().top - 90;
  }

  // The search: every section of every page, fetched when the box is first used.
  const find = document.getElementById('find');
  if (find) {
    const found = document.getElementById('found'), list = document.getElementById('contents');
    let sections;
    const look = async () => {
      const words = find.value.toLowerCase().split(/\s+/).filter(Boolean);
      list.hidden = words.length > 0; found.textContent = '';
      if (!words.length) return;
      try { sections ||= fetch('/search.json').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(all => all.map(s => [...s, s[1].toLowerCase(), s[2].toLowerCase(), s[3].toLowerCase()])); await sections; }
      catch { sections = undefined; found.append(el('p', '', 'The search could not be loaded. Check your connection and try again.')); return; }
      const asked = find.value, hits = [];
      for (const s of await sections) {
        let score = 0;
        for (const w of words) {
          const one = (s[5] === w ? 40 : s[5].includes(w) ? 20 : 0) + (s[4].includes(w) ? 6 : 0) + Math.min(5, s[6].split(w).length - 1);
          if (!one) { score = 0; break; }
          score += one;
        }
        if (score) hits.push([score + (s[0].startsWith('/learn/') ? 8 : 0), s]);
      }
      if (asked !== find.value) return;
      found.textContent = '';
      hits.sort((a, b) => b[0] - a[0]);
      found.append(el('p', '', hits.length ? `${hits.length} found` + (hits.length > 12 ? ', the best 12:' : ':') : 'Nothing found. Try one shorter word.'));
      const ul = el('ul');
      for (const [, s] of hits.slice(0, 12)) {
        const at = Math.max(0, s[6].indexOf(words[0]) - 30), a = el('a'), li = el('li');
        a.href = s[0]; a.append(el('b', '', s[2]), el('span', '', s[2] === s[1] ? s[3].slice(at, at + 90) : `${s[1]}: ${s[3].slice(at, at + 80)}`)); li.append(a); ul.append(li);
      }
      found.append(ul);
    };
    find.oninput = look;
    document.addEventListener('keydown', e => {
      if (e.key === '/' && !/INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) { e.preventDefault(); if (!side.classList.contains('open')) more.click(); find.focus(); }
      if (e.key === 'Escape' && e.target === find) { find.value = ''; look(); }
    });
  }

  // What scrolls must be reachable from the keyboard.
  const keyboard = () => {
    for (const e of document.querySelectorAll('pre, .table-wrapper, .wide, .nz-out, .list, .onpage')) {
      if (e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1) e.tabIndex = 0;
    }
  };
  addEventListener('load', keyboard); addEventListener('resize', keyboard);

  window.Nazm = { mount, colour };
  pages();
})();
