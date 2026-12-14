"""Corrige les coquilles du classeur v15 sans toucher à la mise en forme (texte enrichi conservé)."""
import sys, re, openpyxl
from openpyxl.cell.rich_text import CellRichText, TextBlock

CORR = [
 ("prération","préparation"),("d'aucune mécanisme permettant s'assurer la pertinence du jeu de donnée","d'aucun mécanisme permettant de s'assurer de la pertinence du jeu de données"),
 ("vérifiéesa","vérifiées"),("dispostion","disposition"),("les plua adaptés","les plus adaptés"),("probléme","problème"),
 ("prtaique","pratique"),("abberantes","aberrantes"),("intrustifs","intrusifs"),("Si, non prendre",'Si réponse "B", prendre'),
 ("notammment","notamment"),("notramment","notamment"),("personelles","personnelles"),("activiés","activés"),
 ("d'avaluer","d'évaluer"),("côuteuses","coûteuses"),("Pas contredir ","Ne pas contredire "),("exitance","existence"),
 ("faiseau d'indice","faisceau d'indices"),("individielle","individuelle"),("indépendament","indépendamment"),
 ("internepour","interne pour"),("intéraction","interaction"),("intéragit","interagit"),("inétgrer","intégrer"),
 ("manifstement","manifestement"),("métrqiues doivent être réévaluer","métriques doivent être réévaluées"),
 ("nécéssaire","nécessaire"),("occassionel","occasionnel"),("permiètre","périmètre"),("prédéfinit","prédéfini"),
 ("pseudonomysation","pseudonymisation"),("pysique","physique"),("receuillir","recueillir"),
 ("recomandations","recommandations"),("reentraînement","réentraînement"),("référenciels","référentiels"),
 ("répértorier","répertorier"),("substancielle","substantielle"),("suceptibles","susceptibles"),
 ("suffisament","suffisamment"),("suiivi","suivi"),("traitment","traitement"),("vrifier","vérifier"),("élévé","élevé"),
 ("Le cas échéant,établir","Le cas échéant, établir"),("mises en conformités n’ont pas besoin d’être respecté.","mises en conformité n’ont pas besoin d’être respectées."),
 ("Définition des responsabilité","Définition des responsabilités"),
 ("atteindre\nles mêmes","atteindre les mêmes"),("risque d'atteinte\npour","risque d'atteinte pour"),
 ("Etablir","Établir"),("Etre ","Être "),("Etudier","Étudier"),("Eviter","Éviter"),
]
ETAPE_COL = "Étapes du questionnaire"
PHASES = ["Cadrage/conception","Expérimentation","Développement/intégration","Test/validation","Production","Exploitation/amélioration"]

def fix_text(t, log, where):
    for a,b in CORR:
        if a in t:
            log.append((where,a,b)); t = t.replace(a,b)
    return t

src, dst = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(src, rich_text=True)
ws = wb["Questionnaire simplifié"]
hdr = {c.value: c.column for c in ws[1]}
log, spans = [], []
for row in ws.iter_rows(min_row=2):
    for c in row:
        where = f"{c.coordinate}"
        v = c.value
        if isinstance(v, CellRichText):
            full = "".join(p if isinstance(p,str) else p.text for p in v)
            parts = []
            for p in v:
                if isinstance(p,str): parts.append(fix_text(p, log, where))
                else: parts.append(TextBlock(p.font, fix_text(p.text, log, where)))
            new = CellRichText(parts)
            full_new = "".join(p if isinstance(p,str) else p.text for p in new)
            for a,b in CORR:
                if a in full_new: spans.append((where,a))
            c.value = new
        elif isinstance(v,str):
            c.value = fix_text(v, log, where)
    # nettoyages structurels
    r = row[0].row
    vc = ws.cell(r, hdr["Volet"])
    if isinstance(vc.value,str) and vc.value.strip().upper() == "IA ACT":
        if vc.value != "IA Act": log.append((vc.coordinate, vc.value, "IA Act")); vc.value = "IA Act"
    for ph in PHASES:
        pc = ws.cell(r, hdr[ph])
        if isinstance(pc.value,str):
            n = pc.value.replace("\xa0"," ").strip().upper()
            if n != pc.value: log.append((pc.coordinate, repr(pc.value), n)); pc.value = n
    ec = ws.cell(r, hdr[ETAPE_COL])
    if isinstance(ec.value,str):
        m = re.match(r"(\s*Étape\s*:\s*)(\w)(.*)$", ec.value, re.S)
        if m and m.group(2).islower():
            nv = m.group(1) + m.group(2).upper() + m.group(3)
            log.append((ec.coordinate, ec.value.strip(), nv.strip())); ec.value = nv
wb.save(dst)
for l in log: print(*l, sep=" | ")
print("corrections:", len(log), "| coquilles à cheval sur 2 segments enrichis:", spans)
