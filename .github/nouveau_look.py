"""
Nouveau look de papierpivoine.fr (décembre 2026) : police, couleurs, marques, illustrations.

Appliqué par corriger-site.py dans _site/ uniquement, après les autres retouches :
source/ reste tel que l'outil de design le livre, et une régénération de l'outil
ne défait rien. Pour revenir à l'ancien look : mettre ACTIF = False et publier.

Ce que fait ce module, sur chaque page HTML et chaque feuille CSS de _site/ :
  1. retire les @font-face de Fraunces, Nunito Sans et Caveat, et les remplace par
     des alias vers Atelier Fleur (si ses fichiers webfont sont présents dans
     ajouts/nouveau-look/polices/) puis EB Garamond (licence libre OFL) : les pages
     gardent leurs noms de police, seule la police dessinée change ;
  2. remplace l'ancienne palette par celle de la charte (CHARTE_GRAPHIQUE 0.2) ;
  3. ajoute nouveau-look.css après les styles de chaque page ;
  4. écrit « Papier Pivoine » avec « Pivoine » en italique dans l'en-tête et le pied ;
  5. remplace chaque dessin du kit (Camélia, Bao, icônes, scènes) par une image de même
     taille : un objet de la collection HYGGE en pivoine profonde, le vrai produit, ou
     rien (ajouts/nouveau-look/remplacements/, mêmes chemins que dans assets/) ;
  6. remplace le favicon par le « P » dans son disque pivoine.

Atelier Fleur : depuis le 6 décembre 2026, les fichiers webfont (fournis par Camélia avec sa
licence web) sont dans ajouts/nouveau-look/polices/. Jamais les .otf de la licence bureau.
Pour une mise à jour de la police : déposer dans ajouts/nouveau-look/polices/ les fichiers
atelier-fleur-regular.woff2, -italic.woff2, -bold.woff2, -bold-italic.woff2 (noms exacts),
publier, et la police change toute seule.
"""
import re
import shutil
from pathlib import Path

ACTIF = True

ICI = Path(__file__).resolve().parent.parent / "ajouts" / "nouveau-look"
POLICES = ICI / "polices"
CSS_URL = "/assets/nl/nouveau-look.css"

# Ancienne couleur → couleur de la charte. Insensible à la casse.
PALETTE = {
    "#E26D5F": "#C8645A",   # pivoine vive → pivoine profonde
    "#C9574A": "#A9524A",   # pivoine foncée (survol)
    "#FCF6F2": "#F5EFE6",   # fond site → papier
    "#FBF6EE": "#F5EFE6",   # papier du kit → papier
    "#F6EDE5": "#EFE5D9",   # second fond
    "#33321E": "#2B2521",   # contour site → encre
    "#B2BD88": "#E9DCCF",   # sauge → sable
    "#A9B97F": "#E9DCCF",   # vert des icônes → sable
    "#EAD9AC": "#E9DCCF",   # sable site → sable
    "#F2C66D": "#E9DCCF",   # moutarde → sable
    "#EDBB85": "#E9DCCF",   # abricot → sable
    "#DDA9A0": "#EAD3CC",   # rose poudré → poudre
    "#F8E4DD": "#F1E3DD",   # rose clair
    "#F7D9D3": "#EAD3CC",
    "#F6DCD4": "#EAD3CC",
    "#FBEDEA": "#F3E6E1",   # teinte de section rose
    "#F7F0DE": "#EFE5D9",   # teinte de section sable
    "#AFC2D8": "#E9DCCF",   # bleu → sable
}
RGBA = [(r"rgba\(\s*226\s*,\s*109\s*,\s*95", "rgba(200,100,90")]

FONT_FACE = re.compile(
    r"@font-face\s*\{[^{}]*?font-family\s*:\s*['\"]?(?:Fraunces|Nunito Sans|Caveat)['\"]?[^{}]*\}",
    re.IGNORECASE)
GOOGLE = re.compile(r'<link[^>]+fonts\.(?:googleapis|gstatic)\.com[^>]*>\s*', re.IGNORECASE)

FAVICONS = {
    "favicon.png": "p-disque-512.png",
    "favicon-48.png": "p-disque-48.png",
    "apple-touch-icon.png": "apple-touch-icon-p-180.png",
}


def _src(style):
    """Sources of one face: Atelier Fleur first when its webfont files are here."""
    af = {"regular": "atelier-fleur-regular", "italic": "atelier-fleur-italic",
          "bold": "atelier-fleur-bold", "bold-italic": "atelier-fleur-bold-italic"}[style]
    eb = {"regular": "eb-garamond-latin-400-normal", "italic": "eb-garamond-latin-400-italic",
          "bold": "eb-garamond-latin-600-normal", "bold-italic": "eb-garamond-latin-600-italic"}[style]
    parts = []
    if (POLICES / f"{af}.woff2").exists():
        parts.append(f"url('/assets/nl/polices/{af}.woff2') format('woff2')")
    parts.append(f"url('/assets/nl/polices/{eb}.woff2') format('woff2')")
    return ",".join(parts)


def font_faces():
    faces = []
    def face(family, style, weight, src):
        faces.append(f"@font-face{{font-family:'{family}';font-style:{style};font-weight:{weight};"
                     f"font-display:swap;src:{_src(src)}}}")
    for fam in ("Atelier Fleur", "EB Garamond", "Nunito Sans"):
        face(fam, "normal", "100 600", "regular")
        face(fam, "normal", "700 1000", "bold")
        face(fam, "italic", "100 600", "italic")
        face(fam, "italic", "700 1000", "bold-italic")
    # Script: one giant word or one short aside (charte 0.1); only when its files are here
    for w, f in (("100 600", "script-regular"), ("700 1000", "script-bold")):
        if (POLICES / f"atelier-fleur-{f}.woff2").exists():
            faces.append(f"@font-face{{font-family:'Atelier Fleur Script';font-style:normal;font-weight:{w};"
                         f"font-display:swap;src:url('/assets/nl/polices/atelier-fleur-{f}.woff2') format('woff2')}}")
    # headlines: Regular whatever weight the page asks for (charte 0.1)
    face("Fraunces", "normal", "1 1000", "regular")
    face("Fraunces", "italic", "1 1000", "italic")
    # the handwritten voice: Italic
    face("Caveat", "normal", "1 1000", "italic")
    face("Caveat", "italic", "1 1000", "italic")
    return "\n".join(faces) + "\n"


def recolorer(texte):
    for old, new in PALETTE.items():
        texte = re.sub(re.escape(old), new, texte, flags=re.IGNORECASE)
    for pat, rep in RGBA:
        texte = re.sub(pat, rep, texte)
    return texte


def _data_svg(m):
    import base64
    try:
        svg = base64.b64decode(m.group(1)).decode("utf-8")
    except Exception:
        return m.group(0)
    return "data:image/svg+xml;base64," + base64.b64encode(recolorer(svg).encode("utf-8")).decode("ascii")


def traiter_css(texte):
    return recolorer(FONT_FACE.sub("", texte))


def traiter_html(texte):
    texte = GOOGLE.sub("", texte)
    texte = re.sub(r"(<style[^>]*>)(.*?)(</style>)",
                   lambda m: m.group(1) + traiter_css(m.group(2)) + m.group(3),
                   texte, flags=re.DOTALL | re.IGNORECASE)
    texte = re.sub(r'style="([^"]*)"', lambda m: 'style="' + recolorer(m.group(1)) + '"', texte)
    texte = re.sub(r"(<svg\b.*?</svg>)", lambda m: recolorer(m.group(1)), texte, flags=re.DOTALL)
    texte = re.sub(r"data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)", _data_svg, texte)
    # the wordmark in live text: « Papier Pivoine » with « Pivoine » in italic
    texte = re.sub(r"(>\s*)Papier Pivoine(\s*</(?:a|span|b|strong)>)",
                   r'\1<span class="nl-marque">Papier Pivoine</span>\2', texte)
    # « Camélia » in a heading: Script Bold in deep peony (Camélia, Dec 6)
    texte = re.sub(r"(<h[1-3][^>]*>)(.*?)(</h[1-3]>)",
                   lambda m: m.group(1) + re.sub(r"(?<![\w>])Camélia(?![\w<])", '<span class="nl-script">Camélia</span>', m.group(2)) + m.group(3),
                   texte, flags=re.DOTALL)
    if CSS_URL not in texte and "</head>" in texte:
        texte = texte.replace("</head>", f'<link rel="stylesheet" href="{CSS_URL}">\n</head>', 1)
    return texte


def appliquer(sortie, pages, erreurs):
    if not ACTIF:
        return []
    cible = sortie / "assets" / "nl"
    (cible / "polices").mkdir(parents=True, exist_ok=True)
    for f in POLICES.glob("*.woff2"):
        shutil.copy2(f, cible / "polices" / f.name)
    css = font_faces() + (ICI / "nouveau-look.css").read_text(encoding="utf-8")
    (cible / "nouveau-look.css").write_text(css, encoding="utf-8")
    for f in (ICI / "marques").glob("*.png"):
        shutil.copy2(f, cible / f.name)

    # the drawings, replaced file by file at the same path
    remp = ICI / "remplacements"
    n = 0
    for f in remp.rglob("*"):
        if f.is_file():
            dst = sortie / f.relative_to(remp)
            if dst.exists():
                shutil.copy2(f, dst); n += 1
    # favicons
    for nom, mq in FAVICONS.items():
        if (sortie / "assets" / nom).exists():
            shutil.copy2(ICI / "marques" / mq, sortie / "assets" / nom)
    svg = sortie / "assets" / "favicon.svg"
    if svg.exists():
        svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">'
                       '<image href="/assets/nl/p-disque-180.png" width="64" height="64"/></svg>')

    for css_file in sortie.rglob("*.css"):
        if css_file.parent == cible:
            continue
        css_file.write_text(traiter_css(css_file.read_text(encoding="utf-8")), encoding="utf-8")
    faites = []
    for page in pages:
        t = page.read_text(encoding="utf-8")
        nt = traiter_html(t)
        if nt != t:
            page.write_text(nt, encoding="utf-8"); faites.append(page)
    if not (cible / "polices" / "eb-garamond-latin-400-normal.woff2").exists():
        erreurs.append("nouveau look : la police EB Garamond manque dans ajouts/nouveau-look/polices/")
    print(f"→ nouveau look : {len(faites)} pages, {n} dessins remplacés, "
          f"police {'Atelier Fleur' if (POLICES / 'atelier-fleur-regular.woff2').exists() else 'EB Garamond (en attendant la licence web d’Atelier Fleur)'}")
    return faites
