"""Rewrite the reference list at the end of manuscript.md from references_resolved.json (idempotent)."""
import json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
refs = json.loads((ROOT / "references_resolved.json").read_text(encoding="utf-8"))
m = (ROOT / "manuscript.md").read_text(encoding="utf-8")
head = m.split("## References")[0]
lst = "\n".join("%d. %s" % (i, r["text"]) for i, r in enumerate(refs, 1))
(ROOT / "manuscript.md").write_text(head + "## References\n\n" + lst + "\n", encoding="utf-8")
print(len(refs), "references written")
