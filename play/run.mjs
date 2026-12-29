import {WASI} from 'node:wasi'; import fs from 'node:fs';
const [,, wasm, mode, file]=process.argv;
const wasi=new WASI({version:'preview1',args:['nazm',mode,fs.readFileSync(file,'utf8')],env:{},returnOnExit:true});
const m=await WebAssembly.compile(fs.readFileSync(wasm)); const i=await WebAssembly.instantiate(m,wasi.getImportObject());
try{process.exitCode=wasi.start(i)}catch(e){console.error('TRAP',e.message);process.exitCode=99}
