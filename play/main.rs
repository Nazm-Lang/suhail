//! Nazm in the browser: the checker, formatter and interpreter of the released toolchain, built for
//! `wasm32-wasip1` and run by `play.js` in a worker. Nothing is sent anywhere.
//!
//! `nazm-play run|check|fmt SOURCE`; the program's own standard input is this one's.
use std::{io, path::Path, process::ExitCode};

use nazm_core::{Outcome, Value, eval::Limits};
use nazm_service::load::{Sources, load_packaged};

const NAME: &str = "main.nz";

struct One(String);

impl Sources for One {
    fn read(&self, path: &Path) -> io::Result<String> {
        if self.exists(path) { Ok(self.0.clone()) } else { Err(io::ErrorKind::NotFound.into()) }
    }
    fn exists(&self, path: &Path) -> bool {
        path.file_name().is_some_and(|n| n == NAME)
    }
}

fn main() -> ExitCode {
    let mut args = std::env::args().skip(1);
    let mode = args.next().unwrap_or_default();
    let source = args.next().unwrap_or_default();
    if mode == "fmt" {
        if let Ok(text) = nazm_syntax::format::format(&source) {
            print!("{text}");
            return ExitCode::SUCCESS;
        }
        // The refusal is reported by the check below, which has the source map.
    }
    let loaded = match load_packaged(Path::new(NAME), Path::new("/"), &One(source), None) {
        Ok(l) => l,
        Err((partial, ds)) => return refused(&ds, &partial.map),
    };
    if mode != "run" {
        let ds = nazm_core::check_map(&loaded.map, &loaded.graph);
        if ds.is_empty() {
            println!("ok");
            return ExitCode::SUCCESS;
        }
        return refused(&ds, &loaded.map);
    }
    let limits = Limits { max_iterations: 200_000_000, max_depth: 400 };
    match nazm_core::run_map(&loaded.map, &loaded.graph, limits, Vec::new()) {
        Outcome::Value(Value::Int(n)) => ExitCode::from(u8::try_from(n).unwrap_or(2)),
        Outcome::Value(_) => ExitCode::SUCCESS,
        Outcome::CheckFailed(ds) => refused(&ds, &loaded.map),
        Outcome::RuntimeFailed(d) => {
            eprint!("{}", d.render(&loaded.map));
            ExitCode::from(2)
        }
    }
}

fn refused(ds: &[nazm_diag::Diagnostic], map: &nazm_span::SourceMap) -> ExitCode {
    for d in ds {
        eprint!("{}", d.render(map));
    }
    eprintln!("nazm: {} error{}", ds.len(), if ds.len() == 1 { "" } else { "s" });
    ExitCode::from(1)
}
