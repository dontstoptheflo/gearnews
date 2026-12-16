"""Prüft alle Ausgaben in data/ und schreibt data/index.json neu. Aufruf: python3 build_index.py"""
import json, pathlib, re, sys
D = pathlib.Path(__file__).parent / "data"
RUBRIKEN = {"updates", "neuheiten", "gitarre", "deals"}
index, fehler = [], []
for f in sorted(D.glob("????-??-??.json"), reverse=True):
    try:
        d = json.loads(f.read_text("utf-8"))
        if d["date"] != f.stem: fehler.append(f"{f.name}: date passt nicht zum Dateinamen")
        ids = set()
        for n in d["items"]:
            wo = f"{f.name}/{n.get('id')}"
            if not re.fullmatch(r"[a-z0-9-]+", n["id"]) or n["id"] in ids: fehler.append(f"{wo}: id ungültig oder doppelt")
            ids.add(n["id"])
            if n["category"] not in RUBRIKEN: fehler.append(f"{wo}: category unbekannt")
            if not n["title"]: fehler.append(f"{wo}: title fehlt")
            for k in ("source", "maker"):
                if n.get(k) and not (n[k]["name"] and re.match(r"https?://", n[k]["url"])): fehler.append(f"{wo}: {k} unvollständig")
        index.append({"date": d["date"], "items": [{"id": n["id"], "title": n["title"]} for n in d["items"]]})
    except (KeyError, TypeError, ValueError) as e:
        fehler.append(f"{f.name}: {type(e).__name__} {e}")
if fehler: sys.exit("\n".join(fehler))
(D / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", "utf-8")
print(len(index), "Ausgaben,", sum(len(e["items"]) for e in index), "Meldungen")
