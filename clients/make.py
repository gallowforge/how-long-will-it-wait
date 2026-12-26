"""Writes the programs of every client from src/ (which ones: variants.py) and builds those that need building. Runs in `./box install`."""
import pathlib, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
C = pathlib.Path("/lab/clients"); ENV = pathlib.Path("/lab/env"); B = ENV / "built"; sys.path.insert(0, str(C)); sys.dont_write_bytecode = True
from variants import V, exists, program
def sh(cmd, cwd=None, **env):
    import os
    r = subprocess.run(cmd, cwd=cwd, env=os.environ | env, capture_output=True, text=True)
    if r.returncode: print("FAILED", " ".join(map(str, cmd)), r.stdout[-1500:], r.stderr[-1500:]); sys.exit(1)
jobs = []
for f in sorted((C / "src").iterdir()):
    if f.name == "README.md": continue
    for v in V:
        if not exists(f.stem, f.read_text(), v): continue
        d = B / f.stem / v; d.mkdir(parents=True, exist_ok=True)
        name = {".java": "Main.java", ".go": "main.go", ".rs": "main.rs", ".cs": "app.cs"}.get(f.suffix, "prog" + f.suffix)
        text = program(f.read_text(), v)
        if f.suffix == ".cs": text = ("#:package RestSharp@114.1.0\n" if f.stem == "restsharp" else "") + "#:property PublishAot=false\n" + text
        (d / name).write_text(text); jobs.append((f, v, d / name))
R = ENV / "root"
def go(j):
    f, v, p = j; dst = ENV / "go-src" / "cmd" / f"{f.stem}-{v}"; dst.mkdir(parents=True, exist_ok=True); shutil.copy(p, dst / "main.go")
    sh(["go", "build", "-p", "2", "-o", p.parent / "prog", f"./cmd/{f.stem}-{v}"], ENV / "go-src", GOPATH=str(R / "gopath"), GOTOOLCHAIN="local", GOFLAGS="-mod=mod")
def java(j): sh(["javac", "-cp", "/lab/env/java-lib/*", "-d", str(j[2].parent), str(j[2])])
def cs(j): sh(["dotnet", "build", str(j[2]), "-c", "Release", "-o", str(j[2].parent / "bin")], str(j[2].parent), DOTNET_CLI_TELEMETRY_OPTOUT="1", DOTNET_ROOT=str(R / "dotnet"))
def rust(js):
    d = ENV / "rust-src"; (d / "src/bin").mkdir(parents=True, exist_ok=True)
    if not (d / "Cargo.toml").exists():
        (d / "Cargo.toml").write_text('[package]\nname = "lab"\nversion = "0.1.0"\nedition = "2024"\n[dependencies]\nreqwest = "=0.13.5"\nureq = "=3.6.0"\ntokio = { version = "1", features = ["full"] }\n')
    for f, v, p in js: shutil.copy(p, d / "src/bin" / f"{f.stem}-{v}.rs")
    sh(["cargo", "build", "--locked", "--release", "-j", "4"], d, CARGO_HOME=str(R / "cargo"), RUSTUP_HOME=str(R / "rustup"))
    for f, v, p in js: shutil.copy(d / "target/release" / f"{f.stem}-{v}", p.parent / "prog")
want = sys.argv[1:] or [".go", ".java", ".cs", ".rs"]
by = lambda s: [j for j in jobs if j[0].suffix == s]
with ThreadPoolExecutor(3) as ex:
    fs = []
    if ".rs" in want: fs.append(ex.submit(rust, by(".rs")))
    for s, fn in ((".go", go), (".java", java)): fs += [ex.submit(fn, j) for j in by(s) if s in want]
    [x.result() for x in fs]
for n in ("25", "26"):  # the same program on two older Javas
    d = B / f"java-httpclient-{n}" / "real"
    if ".java" in want: d.mkdir(parents=True, exist_ok=True); shutil.copy(B / "java-httpclient/real/Main.java", d); sh([str(R / f"jdk{n}/bin/javac"), "-d", str(d), str(d / "Main.java")])
for j in by(".cs"):
    if ".cs" in want: cs(j)
for f in {j[0] for j in by(".mjs")}: shutil.copytree(B / f.stem, ENV / "js/run" / f.stem, dirs_exist_ok=True)  # Node looks for packages beside the program
print("built", want, len(jobs))
