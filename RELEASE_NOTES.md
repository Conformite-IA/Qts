# Notes de version

Ce dépôt ne dispose pas encore de numérotation d’application formelle dans les fichiers. Les livraisons sont désignées ici par **version livrable** ; la **version du référentiel** reste celle indiquée dans `referentiel.json` et le pied de page.

---

## 1.0.5 — 2026-12-14

Référentiel inchangé (**3.1.5**).

### Sécurité

- **jsPDF 2.5.1 → 4.2.1** : corrige plusieurs vulnérabilités publiées (AcroForm, images GIF/BMP, `addJS`, version Node.js). L'application n'utilisait pas ces fonctions, mais la version 2.5.1 était signalée par les scanners. Le PDF généré est identique (mêmes pages, même mise en page).
- Adresse du contact sécurité corrigée dans `SECURITY.md`.

### Dépôt et publication

- **Site réduit** : le workflow `pages.yml` ne publie plus que les cinq fichiers de la page ; scripts, tests et documentation ne sont plus servis par le site.
- Classeur Excel source retiré du dépôt (il reste dans l'historique Git).
- **Tests automatiques** (`tests.yml`) à chaque pull request : cohérence de la copie embarquée, navigation, export PDF, parcours des six phases.
- `scripts/sync_embedded.py --check` : vérifie sans modifier.
- Licence **Etalab 2.0** (`LICENSE`).

---

## 1.0.4 — 2026-12-14

### Contenu et données (référentiel **3.1.5**)

- Référentiel régénéré depuis **`30_11_2026 questionnaire_DGFIP_v15.xlsx`**, après correction des coquilles dans une copie **`…_v15_corrige.xlsx`** (105 corrections, gras conservé ; script `scripts/corrige_excel.py`).
- **28 questions** (27 auparavant) : l'ancienne RIA-07 est scindée en **RIA-07 « Le processus de qualité des données »** et **RIA-13 « Conformité des opérations de traitement pour la préparation des données et notamment de l'annotation »**.
- Nouvelle phase **Expérimentation** (clé `experimentation`, entre Cadrage et Développement) : 17 questions applicables.
- Nouveau champ **`mesures.detail_experimentation`** (colonne « Info en cas d'étape expérimentation ») : remplace « Détail des mesures » à l'écran et dans le PDF quand la phase évaluée est l'expérimentation. Renseigné pour RGPD-01, 02, 04, 05, 07 et RIA-03 ; les autres questions reprennent le détail habituel.
- Nouveau champ **`qualification: true`** (SIA-01, RGPD-01, RGPD-06, RIA-03, RIA-02, RIA-12) et nouveau champ **`liens`** (liste `{url, libelle}`).
- Liens corrigés : AFNOR-01/02 (libellé ADEME mêlé à l'URL) et TRANS-01 (deux URL dans un seul lien) étaient non cliquables.
- Volet de SIA-01 normalisé (« IA ACT » → « IA Act ») ; valeurs OUI/NON nettoyées (espaces insécables).

### Navigation (`navigation.json`)

- Sauts du classeur appliqués : **RIA-03 A → RIA-12**, **RIA-02 A/B → RIA-05**, **RIA-12 B → RIA-05**. Le saut RIA-06 → « qualité des données » n'est **pas** appliqué (il rendait RIA-13 inaccessible hors expérimentation).
- Message d'arrêt de RIA-01 corrigé (pratique interdite, article 5).

### Moteur (`index.html`)

- **« Je ne sais pas »** suit désormais sa propre règle (`je_ne_sais_pas`, question suivante) au lieu d'être traité comme une réponse B : il n'arrête plus le questionnaire sur RIA-01 et ne supprime plus les volets sur SIA-01. Il reste compté **non conforme** dans le bilan.
- **Questions de qualification hors score** : elles ne sont plus comptées conformes ni non conformes. Le bilan et le PDF affichent une section « Qualification du projet » ; une réponse B y figure dans le plan d'action avec la mention « À prendre en compte (hors score) ».
- **Sauts vers une question non applicable à la phase** : le parcours reprend à la première question applicable qui suit la cible, au lieu de la question suivante. Les questions sautées sont marquées N/A.
- Tri du plan d'action corrigé (« bloquant » était classé en dernier).
- Les messages de navigation (`message`) s'affichent sur la question suivante ; le message d'arrêt s'affiche dans le bandeau.
- Fin de questionnaire garantie : une règle « suivant » sur la dernière question mène au bilan.
- « Revenir au questionnaire » réaffiche la dernière question répondue.
- Bilan et PDF signalés « partiels » après un arrêt.
- Liens : seules les URL `https://` sont rendues cliquables ; liens multiples gérés.
- PDF : la valeur « Phase évaluée » est réduite si un mot est trop long (plus de césure au milieu de « Expérimentation »).
- Noms de volets alignés entre `config.json`, la configuration embarquée et le référentiel.

### Effets attendus sur les résultats

- Les scores baissent en général par rapport à la v3.14 : SIA-01 et RGPD-01 étaient auparavant comptées **conformes** quelle que soit la réponse ; les quatre autres questions de qualification étaient comptées non conformes en réponse B.
- Sur les phases existantes, les questions posées sont identiques à la v3.14, à l'ajout de RIA-13 près (Développement, Test, Production, Exploitation).

### Tests

- `tests/` : simulation automatisée (jsdom) de 609 parcours distincts par phase (toutes les combinaisons de réponses A / B / « Je ne sais pas » sur les 7 questions qui déclenchent des sauts), comparés à un calcul indépendant de la navigation, des compteurs, du score et du plan d'action ; contrôles du bouton Retour, de l'arrêt et de l'export PDF.

---

## 1.0.3 — 2026-05-21

### Contenu et données

- Référentiel régénéré depuis **`questionnaire_v3.14.xlsx`** (version référentiel **3.1.4**).
- Import : fusion par défaut **`--merge title`** (ordre Excel respecté ; rattachement `id`/criticité par titre après normalisation). Option **`--merge positional`** pour l’ancien mode par rang.
- Métadonnées **`navigation.json`** alignées sur la version du référentiel ; bloc embarqué dans **`index.html`** mis à jour.

---

## 1.0.2 — 2026-05-06

### Contenu et données

- Référentiel régénéré depuis **`Questionnaire IA v312.xlsx`** (version référentiel **3.1.2**).
- Script d’import documenté : `scripts/xlsx_to_referentiel.py` (nécessite **openpyxl**).

### Interface et PDF

- Contours des blocs de réponse A/B plus visibles ; premier paragraphe des réponses et des mesures en **gras** selon les sauts de paragraphe du tableur (double saut de ligne).
- Distinction explicite entre **En savoir plus** (colonne Contexte) et **Référence juridique** (lien) dans le bilan HTML, le volet « Je ne sais pas » et l’export PDF ; détail des mesures en section séparée « Détail des mesures ».
- L’**étape** du questionnaire est affichée sous le titre de la question (et sous le titre dans le PDF du plan d’action) pour éviter la confusion avec un titre long.

### Fichiers de configuration

- Alignement des métadonnées `navigation.json` sur la version **3.1.2** du référentiel.

---

## 1.0.1 — 2026-05-05

Version livrable axée sur la sécurité frontale, la cohérence des dépendances et la documentation de conformité.

### Sécurité

- Ajout de l’attribut **Subresource Integrity (SRI)** sur les feuilles de style DSFR (`dsfr.min.css`, `icons.min.css`) servies depuis jsDelivr.
- Correction du chargement **jsPDF** : passage à une URL CDNjs **fonctionnelle** (`2.5.1` au lieu d’un fichier `2.5.2` inexistant sur CDNjs).
- Ajout du **SRI** sur le script jsPDF.
- Suppression du **fallback dynamique** vers `unpkg.com`, qui chargeait une dépendance sans contrôle d’intégrité depuis une deuxième origine.
- Durcissement partiel de la **Content-Security-Policy** : directives `base-uri 'none'` et `object-src 'none'` ; retrait de `https://unpkg.com` de `script-src`.

### Interface et formulation

- Ajustement des mentions du **pied de page** pour refléter l’état réel du service : formulation plus prudente sur l’accessibilité et les données, mention du **SRI** aux côtés de la CSP.

### Documentation

- Ajout de `SECURITY.md` : périmètre technique, mesures présentes dans le front et chantiers NIS2 hors code.
- Ajout de `DECLARATION-RGESN.md` : première déclaration d’écoconception et liste d’actions restantes.
- Ajout du présent fichier `RELEASE_NOTES.md` et de `README.md`.

### Référentiel

- Aucun changement de contenu réglementaire dans cette livraison : référentiel inchangé **v3.1.1** (date `2026-05-01` dans les données).

### Limitations connues (inchangées ou à poursuivre)

- La CSP autorise encore `'unsafe-inline'` pour les styles et scripts contenus dans `index.html`.
- Les ressources DSFR et jsPDF restent chargées depuis des **CDN** : mitigation renforcée par le SRI, mais pas encore **self-hosting**.
- Le référentiel complet peut être dupliqué entre `referentiel.json` et le bloc embarqué dans `index.html`, ce qui alourdit la page initiale.

---

## Historique synthétique (avant 1.0.1)

Les modifications antérieures ne sont pas tracées dans ce dépôt. La base fonctionnelle existante avant cette livraison comportait notamment :

- Application statique `index.html` avec questionnaire guidé, bilan et export PDF.
- Données `referentiel.json`, `navigation.json`, `config.json`.
- Schéma DSFR visuel, en-têtes de sécurité HTTP équivalents (meta), gestion d’accessibilité partielle (skiplinks, rôles ARIA, focus).
