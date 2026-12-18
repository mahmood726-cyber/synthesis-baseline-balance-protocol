"""Resolve every reference from PubMed (esummary) or arXiv and write references_resolved.json (added after the frozen run).
Usage: python code/resolve_references.py references_resolved.json
Fails closed if a resolved record does not contain the expected title word and first author."""
import json, re, sys, time, urllib.request

# (key, PMID or None, arXiv id or None, word that must appear in the resolved title, first author expected)
ITEMS = [
    ("senn1994", "7997705", None, "baseline balance", "Senn"),
    ("roberts1999", "10406763", None, "baseline imbalance", "Roberts"),
    ("consort", "20332509", None, "CONSORT", "Schulz"),
    ("carlisle2017", "28580651", None, "non-random sampling", "Carlisle"),
    ("tausk", None, "2209.00131", "", "Tausk"),
    ("bolland2023", "36584733", None, "categorical", "Bolland"),
    ("bolland2025", "39829675", None, "categorical", "Bolland"),
    ("barnett", "37360941", None, "dispersion", "Barnett"),
    ("sherry2023", "37827064", None, "baseline", "Sherry"),
    ("zarin2011", "21366476", None, "results database", "Zarin"),
    ("tse2018", "29802130", None, "10 issues", "Tse"),
    ("strobe", "17941714", None, "STROBE", ""),
    ("almarzouki2005", "16052019", None, "data real", "Al-Marzouki"),
    ("carlisle2021", "33040331", None, "zombie", "Carlisle"),
]


def get(url, raw=False):
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=60) as r:
                return r.read().decode("utf-8") if raw else json.load(r)
        except Exception:
            time.sleep(3 * (i + 1))
    raise SystemExit("could not fetch " + url)


def main(out):
    refs = []
    for key, pmid, arxiv, word, author in ITEMS:
        time.sleep(1.0)
        if pmid:
            d = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + pmid)["result"][pmid]
            title = d["title"].rstrip(".")
            names = [a["name"] for a in d["authors"] if a.get("authtype") == "Author"]
            names = ", ".join(names[:6]) + (", et al" if len(names) > 6 else "")
            doi = next((a["value"] for a in d["articleids"] if a["idtype"] == "doi"), None)
            pages = d.get("pages", "")
            year = d["pubdate"][:4]
            where = "%s. %s;%s%s%s." % (d["source"], year, d.get("volume", ""),
                                        "(%s)" % d["issue"] if d.get("issue") else "", ":" + pages if pages else "")
        else:
            x = get("http://export.arxiv.org/api/query?id_list=" + arxiv, raw=True)
            entry = x.split("<entry>")[1]
            title = re.sub(r"\s+", " ", re.search(r"<title>(.*?)</title>", entry, re.S).group(1)).strip()
            au = re.findall(r"<name>(.*?)</name>", entry)
            au = ["%s %s" % (a.split()[-1], "".join(w[0] for w in a.split()[:-1])) for a in au]
            names = ", ".join(au[:6]) + (", et al" if len(au) > 6 else "")
            year = re.search(r"<published>(\d{4})", entry).group(1)
            doi = "10.48550/arXiv." + arxiv
            where = "arXiv:%s (preprint, %s)." % (arxiv, year)
        if word.lower() not in title.lower() or not (names.split()[0].startswith(author) or not author):
            raise SystemExit("reference %s does not match: %s | %s" % (key, names, title))
        text = "%s%s. %s%s%s" % (names + ". " if names else "", title, where, " PMID: %s." % pmid if pmid else "", " doi:%s" % doi if doi else "")
        refs.append({"key": key, "pmid": pmid, "arxiv": arxiv, "doi": doi, "year": year, "title": title, "text": text})
    with open(out, "w", encoding="utf-8") as f:
        json.dump(refs, f, indent=1, ensure_ascii=False)
    for i, r in enumerate(refs, 1):
        print(i, r["text"])


if __name__ == "__main__":
    main(sys.argv[1])
