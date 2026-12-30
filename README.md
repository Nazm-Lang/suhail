# suhail

**The [nazm.dev](https://nazm.dev) website and book.**

*Suhail* (Canopus) is the star Arab navigators steered by — the guide.

The site is an [mdBook](https://rust-lang.github.io/mdBook/) (0.5.4) built from the documentation
**committed** in the [compiler repository](https://github.com/Nazm-Lang/nazm): `deploy.sh` reads it
through `git archive` at a ref, so a working tree's uncommitted edits never reach the site.
The pages of `docs/user/` are published as `plain.py` leaves them: without milestone names, dates of decisions and
links to internal documents, which the repository keeps. `site/SUMMARY.md` is the table of contents, and a page in `site/`
takes the place of the repository's page of that name;
`docs/internal/` is GitHub-only and never built.

| File | |
| --- | --- |
| `plain.py` | what a reader does not need is taken out here: which pages, sections and words |
| `prep.py` | turns `docs/user/` and the repository's `README.md` into the book's source; links to anything not published point at GitHub |
| `site/` | the site's own pages (home, playground, ten lessons, installing, coming from other languages, lower AI costs) and the design of every page: `page.html`, `nav.html`, `footer.html`, `static/nazm.css` |
| `site.py` | takes the text of each page mdBook made and puts it in that design, with the contents list, the search, descriptions and `sitemap.xml` |
| `play/` | Nazm's checker, formatter and interpreter built to WebAssembly, so every program on the site runs in the visitor's browser |
| `check.py` | runs every program on the site's own pages with the installed `nazm` and with the browser module, and compares the output with the page |
| `server/` | the web server's settings for nazm.dev, and the check of a built site against their security policy |
| `deploy.sh` | build at a ref, check, then rsync to the web root |

```sh
cp deploy.env.example deploy.env   # REPO, HOST, WEBROOT for this machine
NO_DEPLOY=1 ./deploy.sh v0.9.0     # build only, into build/book
./deploy.sh v0.9.0                 # build and deploy
```

`bin/mdbook` is the mdBook binary (not committed). The build also needs the released `nazm`, Node.js and
rustup's `wasm32-wasip1` target; `bin/nazm-play.wasm` is built when the ref or `play/` changes. A test of a
program on a page is a `` ```nazm `` block followed by an `` ```output `` block (`nazm,fails` for one that is refused:
the page then says above it that the mistake is on purpose).

Contributions are not accepted yet. Licence: Apache License 2.0 with LLVM Exceptions —
[`LICENSE`](LICENSE). The documentation the site publishes is the compiler repository's, under its
licences.

## The server

`server/nazm.dev.conf` is `/etc/nginx/sites-available/nazm.dev.conf`. After a change, copy it there, then
`sudo nginx -t && sudo systemctl reload nginx`. certbot renews the certificate through
`/.well-known/acme-challenge/` on port 80 and reloads nginx; `sudo certbot renew --cert-name nazm.dev --dry-run`
tries it. An upgrade of mdBook changes its inline scripts: `server/hashes.py build/book` names the new hashes.
