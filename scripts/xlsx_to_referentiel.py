#!/usr/bin/env python3
"""Import du classeur « Questionnaire simplifié » vers referentiel.json (format v3.1.5).

- Lit le texte enrichi (gras -> <b>…</b>), échappe le reste en entités HTML (format attendu par index.html).
- Normalise le texte pour un affichage sûr en HTML et en PDF (Helvetica / WinAnsi).
- Rattache identifiant et criticité par titre normalisé depuis l'ancien référentiel ; table NOUVEAUX_IDS sinon.
"""
import argparse, html, json, re, sys, unicodedata
import openpyxl
from openpyxl.cell.rich_text import CellRichText

PHASES = [("cadrage","Cadrage/conception"),("experimentation","Expérimentation"),("developpement","Développement/intégration"),
          ("test","Test/validation"),("production","Production"),("exploitation","Exploitation/amélioration")]
COLS = {"volet":"Volet","titre":"Titre / Sujet","rep_a":"Réponse A — OUI","rep_b":"Réponse B — NON","contexte":"Contexte",
        "resume":'Mesures en cas de réponse "B",',"detail":"Info","detail_xp":"Info en cas d'étape du questionnaire \"expérimentation\"",
        "etape":"Étapes du questionnaire","lien":"Lien"}
# Titres (normalisés) -> identifiant, pour les questions sans équivalent de titre dans l'ancien référentiel
NOUVEAUX_IDS = {
    "conformité des opérations de traitement pour la préparation des données et notamment de l'annotation": "RIA-13",
    "le processus de qualité des données": "RIA-07",
}
QUALIFICATION = {"SIA-01","RGPD-01","RGPD-06","RIA-03","RIA-02","RIA-12"}
VOLETS = {"ia act":"IA Act","rgpd":"RGPD","afnor / rgesn":"AFNOR / RGESN","ia act / afnor / rgesn":"IA Act / AFNOR / RGESN"}

CHAR_MAP = {"✅":"", "❌":"", "️":"", "→":"->", " ":" ", " ":" ", "​":"", "­":"",
            "\r\n":"\n", "\r":"\n", "\t":" "}

def norm_title(t):
    t = html.unescape(re.sub(r"<[^>]+>", "", str(t or "")))
    for a,b in CHAR_MAP.items(): t = t.replace(a,b)
    t = t.replace("’","'").replace(" "," ")
    return re.sub(r"\s+"," ",t).strip().lower()

def runs(value):
    """Liste de (texte, gras)."""
    if value is None: return []
    if isinstance(value, CellRichText):
        out = []
        for p in value:
            if isinstance(p,str): out.append((p, False))
            else: out.append((p.text, bool(p.font is not None and p.font.b)))
        return out
    return [(str(value), False)]

def clean_plain(t):
    for a,b in CHAR_MAP.items(): t = t.replace(a,b)
    t = unicodedata.normalize("NFC", t)
    t = "".join(ch for ch in t if ch == "\n" or unicodedata.category(ch)[0] != "C")
    return t

def to_markup(value):
    segs = [(clean_plain(t), b) for t,b in runs(value)]
    # fusion des segments de même graisse
    merged = []
    for t,b in segs:
        if not t: continue
        if merged and merged[-1][1] == b: merged[-1] = (merged[-1][0]+t, b)
        else: merged.append((t,b))
    out = []
    for t,b in merged:
        if not b or not t.strip():
            out.append(html.escape(t)); continue
        # espaces / sauts de ligne en bordure sortis du gras ; un <b> par ligne (jamais de saut de ligne dans un gras)
        lines = t.split("\n")
        parts = []
        for ln in lines:
            m = re.match(r"^(\s*)(.*?)(\s*)$", ln, re.S)
            lead, core, trail = m.groups()
            parts.append(html.escape(lead) + (f"<b>{html.escape(core)}</b>" if core else "") + html.escape(trail))
        out.append("\n".join(parts))
    s = "".join(out)
    s = s.replace("</b><b>", "")
    # normalisation des blancs
    s = "\n".join(re.sub(r"[  ]{2,}", " ", ln).rstrip() for ln in s.split("\n"))
    s = re.sub(r"\n{3,}", "\n\n", s).strip()
    return s

def yes(v):
    return str(v or "").replace(" "," ").strip().upper() == "OUI"

URL_RE = re.compile(r"https://[^\s<>\"']+")

def parse_links(v):
    """Cellule Lien -> liste [{url, libelle}] ; libellé = texte qui précède l'URL sur sa ligne."""
    txt = clean_plain(str(v or ""))
    links = []
    for line in txt.split("\n"):
        for m in URL_RE.finditer(line):
            url = m.group(0).rstrip(".,;)")
            lib = line[:m.start()].strip().rstrip(":").strip()
            links.append({"url": url, "libelle": lib})
            line = line[m.end():]  # un libellé ne sert qu'à la première URL de la ligne
    rest = URL_RE.sub("", txt)
    if re.search(r"(?i)\b(?:http|javascript|data):", rest):
        raise ValueError(f"Lien non https refusé : {txt!r}")
    return links

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--xlsx", required=True); ap.add_argument("--referentiel", required=True)
    ap.add_argument("--out", required=True); ap.add_argument("--version", required=True); ap.add_argument("--date", required=True)
    a = ap.parse_args()
    old = json.load(open(a.referentiel, encoding="utf-8"))
    by_title = {norm_title(q["titre"]): q for q in old["questions"]}
    ws = openpyxl.load_workbook(a.xlsx, rich_text=True)["Questionnaire simplifié"]
    hdr = {str(c.value): c.column for c in ws[1] if c.value is not None}
    missing = [v for v in list(COLS.values()) + [p[1] for p in PHASES] if v not in hdr]
    if missing: sys.exit(f"Colonnes absentes : {missing}")
    out, seen, warnings = [], set(), []
    for r in range(2, ws.max_row + 1):
        cell = lambda k: ws.cell(r, hdr[COLS[k]]).value
        if not str(cell("titre") or "").strip(): continue
        t = norm_title(cell("titre"))
        prev = by_title.get(t)
        qid = prev["id"] if prev else NOUVEAUX_IDS.get(t)
        if not qid: sys.exit(f"Ligne {r} : titre inconnu, ajouter un identifiant dans NOUVEAUX_IDS : {t}")
        if qid in seen: sys.exit(f"Identifiant dupliqué {qid} (ligne {r})")
        seen.add(qid)
        volet = VOLETS.get(re.sub(r"\s+"," ",str(cell("volet") or "")).strip().lower())
        if not volet: sys.exit(f"Ligne {r} : volet inconnu {cell('volet')!r}")
        detail = to_markup(cell("detail")); detail_xp = to_markup(cell("detail_xp"))
        q = {"id": qid, "volet": volet, "titre": to_markup(cell("titre")), "rep_a": to_markup(cell("rep_a")),
             "rep_b": to_markup(cell("rep_b")), "contexte": to_markup(cell("contexte")), "etape": to_markup(cell("etape")),
             "lien": "", "liens": parse_links(cell("lien")),
             "applicable": {k: yes(ws.cell(r, hdr[lbl]).value) for k,lbl in PHASES},
             "criticite": (prev or {}).get("criticite", "important"),
             "mesures": {"resume": to_markup(cell("resume")), "operatoire": [], "detail": detail}}
        plain = lambda x: re.sub(r"\s+", " ", re.sub(r"</?b>", "", x)).strip()
        if detail_xp and plain(detail_xp) != plain(detail):
            q["mesures"]["detail_experimentation"] = detail_xp
        q["lien"] = q["liens"][0]["url"] if q["liens"] else ""
        if not q["liens"]: del q["liens"]
        if qid in QUALIFICATION: q["qualification"] = True
        if not q["mesures"]["resume"]: sys.exit(f"{qid} : mesures vides")
        if q["applicable"]["experimentation"] and not (detail_xp or detail): warnings.append(f"{qid}: aucun détail pour l'expérimentation")
        if not q["applicable"]["experimentation"] and detail_xp: warnings.append(f"{qid}: info expérimentation renseignée mais question non applicable")
        out.append(q)
    res = {"version": a.version, "date": a.date, "questions": out}
    json.dump(res, open(a.out, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    for w in warnings: print("AVERTISSEMENT", w)
    print(f"{len(out)} questions écrites dans {a.out}")

if __name__ == "__main__":
    main()
