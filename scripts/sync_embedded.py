#!/usr/bin/env python3
"""Recopie referentiel.json et navigation.json dans index.html (constantes EMBEDDED_*), à lancer après chaque import."""
import json, re, sys, os
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
p = os.path.join(root, "index.html"); s = open(p, encoding="utf-8").read()
for name, f in (("EMBEDDED_REFERENTIEL", "referentiel.json"), ("EMBEDDED_NAVIGATION", "navigation.json")):
    obj = json.load(open(os.path.join(root, f), encoding="utf-8"))
    m = re.search(name + r"\s*=\s*", s); _, end = json.JSONDecoder().raw_decode(s[m.end():])
    txt = json.dumps(obj, ensure_ascii=False, indent=2)
    if "</script" in txt.lower(): sys.exit(f"{f} contient </script : refusé")
    s = s[:m.end()] + txt + s[m.end() + end:]
open(p, "w", encoding="utf-8").write(s); print("index.html synchronisé")
