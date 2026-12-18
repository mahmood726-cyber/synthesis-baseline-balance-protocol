"""Build this paper's JATS package with the shared preview scripts, in a temporary copy (a normal preview run clears the
other papers' output), attaching supplement.docx as supplementary material. Results go to jats/.
Needs node and the journal code (PLAINJOURNAL, default as in preview/scripts/build.mjs)."""
import os, pathlib, shutil, subprocess, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
PREVIEW = ROOT.parent.parent / "preview"
FOLDER = ROOT.name

PATCHES = [
    ("const {jatsArticle, figuresOf} = await load('app/xml/jats.js');",
     "const {jatsArticle, figuresOf, supplementsOf} = await load('app/xml/jats.js');"),
    ("const forXml = {...a, full_text: full};",
     "const forXml = {...a, full_text: full, appendices: [{title: 'Supplement: protocol departures, additional tables and STROBE checklist', extension: 'docx'}]};\n"
     "\t\tconst supplements = new Map([[supplementsOf(journal, forXml)[0].name, new Uint8Array(readFileSync(path.join(PAPERS, r.folder, 'supplement.docx')))]]);"),
    ("pmcCheck(xml, {pdf, figures: tiffs, supplements: new Map()})", "pmcCheck(xml, {pdf, figures: tiffs, supplements})"),
    ("figures: tiffs});\n\t\tconst dir", "figures: tiffs, supplements});\n\t\tconst dir"),
    ("for (const [name, bytes] of tiffs) writeFileSync(path.join(dir, name), bytes);",
     "for (const [name, bytes] of [...tiffs, ...supplements]) writeFileSync(path.join(dir, name), bytes);"),
]

def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = pathlib.Path(tmp)
        shutil.copytree(PREVIEW / "scripts", tmp / "preview" / "scripts")
        shutil.copytree(PREVIEW / "pmc-tools", tmp / "preview" / "pmc-tools")
        paper = tmp / "papers" / FOLDER; paper.mkdir(parents=True)
        for name in ("manuscript.md", "supplement.docx"): shutil.copy(ROOT / name, paper / name)
        shutil.copytree(ROOT / "figures", paper / "figures")
        script = tmp / "preview" / "scripts" / "build.mjs"
        text = script.read_text(encoding="utf-8").replace("\r\n", "\n")
        for a, b in PATCHES:
            if text.count(a) != 1: raise SystemExit(f"build.mjs changed; cannot patch: {a}")
            text = text.replace(a, b)
        script.write_text(text, encoding="utf-8")
        run = subprocess.run(["node", str(script), FOLDER], env=os.environ, cwd=tmp)
        out = ROOT / "jats"
        shutil.rmtree(out, ignore_errors=True); out.mkdir()
        for f in (tmp / "preview" / "jats" / FOLDER).iterdir(): shutil.copy(f, out / f.name)
        for f in (tmp / "preview" / "packages").iterdir(): shutil.copy(f, out / f.name)
        for name in ("validation.txt", "fidelity.txt"): shutil.copy(tmp / "preview" / name, out / name)
    print("build exit", run.returncode)
    sys.exit(0 if (out / "validation.txt").exists() else 1)

if __name__ == "__main__":
    main()
