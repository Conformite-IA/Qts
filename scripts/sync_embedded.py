#!/usr/bin/env python3
"""Recopie referentiel.json et navigation.json dans index.html (constantes EMBEDDED_*).

Usage : python3 scripts/sync_embedded.py          -> met à jour index.html
        python3 scripts/sync_embedded.py --check  -> échoue si index.html n'est pas synchronisé
"""
import json, re, sys, os
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
check = "--check" in sys.argv
p = os.path.join(root, "index.html"); s = open(p, encoding="utf-8").read()
ecarts = []
for name, f in (("EMBEDDED_REFERENTIEL", "referentiel.json"), ("EMBEDDED_NAVIGATION", "navigation.json")):
    obj = json.load(open(os.path.join(root, f), encoding="utf-8"))
    m = re.search(name + r"\s*=\s*", s)
    if not m: sys.exit(f"{name} introuvable dans index.html")
    current, end = json.JSONDecoder().raw_decode(s[m.end():])
    if current != obj: ecarts.append(f)
    txt = json.dumps(obj, ensure_ascii=False, indent=2)
    if "</script" in txt.lower(): sys.exit(f"{f} contient </script : refusé")
    s = s[:m.end()] + txt + s[m.end() + end:]
if check:
    if ecarts: sys.exit("index.html n'est pas synchronisé avec : " + ", ".join(ecarts) + " (lancer scripts/sync_embedded.py)")
    print("index.html synchronisé avec referentiel.json et navigation.json")
else:
    open(p, "w", encoding="utf-8").write(s); print("index.html synchronisé")
