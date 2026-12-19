"""
Nouveau look de papierpivoine.fr (décembre 2026) : police, couleurs, marques, illustrations.

Appliqué par corriger-site.py dans _site/ uniquement, après les autres retouches :
source/ reste tel que l'outil de design le livre, et une régénération de l'outil
ne défait rien. Pour revenir à l'ancien look : mettre ACTIF = False et publier.

Ce que fait ce module, sur chaque page HTML et chaque feuille CSS de _site/ :
  1. retire les @font-face de Fraunces, Nunito Sans et Caveat, et les remplace par
     des alias vers Atelier Fleur (ses fichiers webfont, dans ajouts/nouveau-look/polices/) :
     les pages gardent leurs noms de police, seule la police dessinée change. Atelier Fleur
     est la seule police du site, sans police de secours (Camélia, 19 décembre 2026 : la
     famille Atelier Fleur seule, pas même EB Garamond) : les polices nommées en secours
     dans les listes des pages (Georgia, Arial, les polices du système) sont retirées, une
     liste finit sur sa famille générique (serif…), et font-display:block évite qu'une autre
     police s'affiche un instant pendant le chargement ;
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
import json as _json
try:
    DESSINS = set(_json.loads((Path(__file__).resolve().parent.parent / "ajouts/nouveau-look/remplacements/dessins.json").read_text()))
except Exception:
    DESSINS = set()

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
    "#F8E4DD": "#F3E4DF",   # rose clair
    "#F7D9D3": "#EAD3CC",
    "#F6DCD4": "#EAD3CC",
    "#FBEDEA": "#F3E4DF",   # teinte de section rose → rose clair
    "#F7F0DE": "#EFE5D9",   # teinte de section sable
    "#AFC2D8": "#E9DCCF",   # bleu → sable
    "#BF5548": "#8F4038",   # pivoine des petits textes → pivoine sombre (AA sur papier et poudre)
    "#6B6953": "#5E544D",   # gris olive → gris encre (AA)
}
RGBA = [(r"rgba\(\s*226\s*,\s*109\s*,\s*95", "rgba(200,100,90")]

FONT_FACE = re.compile(
    r"@font-face\s*\{[^{}]*?font-family\s*:\s*['\"]?(?:Fraunces|Nunito Sans|Caveat)['\"]?[^{}]*\}",
    re.IGNORECASE)
GOOGLE = re.compile(r'<link[^>]+fonts\.(?:googleapis|gstatic)\.com[^>]*>\s*', re.IGNORECASE)

FAVICONS = {
    "favicon.png": "android-512.png",
    "favicon-48.png": "android-192.png",
    "apple-touch-icon.png": "apple-touch-icon-180.png",
}
SOMBRES = ("et-si/", "mon-cocon-d-hiver/")   # pages whose header and footer sit on a dark colour


def _src(style):
    """Source of one face: Atelier Fleur only, no backup font (Camélia, Dec 19, 2026)."""
    af = {"regular": "atelier-fleur-regular", "italic": "atelier-fleur-italic",
          "bold": "atelier-fleur-bold", "bold-italic": "atelier-fleur-bold-italic"}[style]
    return f"url('/assets/nl/polices/{af}.woff2') format('woff2')"


def font_faces():
    faces = []
    def face(family, style, weight, src):
        faces.append(f"@font-face{{font-family:'{family}';font-style:{style};font-weight:{weight};"
                     f"font-display:block;src:{_src(src)}}}")
    for fam in ("Atelier Fleur", "Nunito Sans"):
        face(fam, "normal", "100 600", "regular")
        face(fam, "normal", "700 1000", "bold")
        face(fam, "italic", "100 600", "italic")
        face(fam, "italic", "700 1000", "bold-italic")
    # Script: one giant word or one short aside (charte 0.1); only when its files are here
    for w, f in (("100 600", "script-regular"), ("700 1000", "script-bold")):
        if (POLICES / f"atelier-fleur-{f}.woff2").exists():
            faces.append(f"@font-face{{font-family:'Atelier Fleur Script';font-style:normal;font-weight:{w};"
                         f"font-display:block;src:url('/assets/nl/polices/atelier-fleur-{f}.woff2') format('woff2')}}")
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


def _taille(px):
    """Atelier Fleur is narrow: small sizes go up so every text stays legible (Camélia, Dec 6)."""
    if px < 11:
        return px
    if px <= 18:
        return max(16.0, px * 1.2)
    if px < 30:
        return px * 1.12
    return px


def _px(m):
    return f"{_taille(float(m.group(1))):.4g}px"


def _rem(m):
    return f"{_taille(float(m.group(1)) * 16):.4g}px"


def agrandir(texte):
    def decl(m):
        val = re.sub(r"(\d+(?:\.\d+)?)px", _px, m.group(2))
        val = re.sub(r"(?<![\d.])(\d*\.?\d+)rem", _rem, val)
        return m.group(1) + val
    texte = re.sub(r"(font-size\s*:\s*)([^;}\"']+)", decl, texte, flags=re.IGNORECASE)
    # the font shorthand: « font:800 12px/1.3 … » (only its size, the first px value)
    return re.sub(r"(font\s*:\s*(?:[a-z]+\s+)*\d*\s*)(\d+(?:\.\d+)?)px",
                  lambda m: m.group(1) + f"{_taille(float(m.group(2))):.4g}px", texte, flags=re.IGNORECASE)


# a named backup font after the first name of a font list (Georgia, Arial, the system fonts, EB Garamond):
# removed, so a list keeps only Atelier Fleur (or a name drawn in Atelier Fleur) and its generic family
# (Camélia, Dec 19, 2026: the Atelier Fleur family only, no other font, not even EB Garamond as a backup)
SECOURS = re.compile(
    r"""\s*,\s*(["']?)(?:EB Garamond|Georgia|Times New Roman|Times|Helvetica Neue|Helvetica|Arial|Roboto|Segoe UI|"""
    r"""system-ui|-apple-system|BlinkMacSystemFont|Bradley Hand|Segoe Script|Segoe Print|Brush Script MT|Comic Sans MS)"""
    r"""\1(?=\s*(?:[,;}!]|$))""", re.IGNORECASE)


def sans_secours(texte):
    return SECOURS.sub("", texte)


def traiter_css(texte):
    return sans_secours(agrandir(recolorer(FONT_FACE.sub("", texte))))


def poser_logos(texte, chemin):
    """The visual system's logo (Dec 6): horizontal in headers, stacked in footers."""
    c = "couleur"   # light header since Dec 9 (cream from Dec 6, 14:32 to Dec 9); the footer is ink, its logo cream
    marque = '<span class="nl-marque">Papier Pivoine</span>'
    def pied(m):
        return m.group(0).replace(marque, '<img class="nl-logo nl-logo-pied" src="/assets/nl/logo-empile-creme.png" alt="Papier Pivoine" width="190" height="94">')
    texte = re.sub(r"<footer\b.*?</footer>", pied, texte, flags=re.DOTALL)
    return texte.replace(marque, f'<img class="nl-logo" src="/assets/nl/logo-horizontal-{c}.png" alt="Papier Pivoine" width="210" height="47">')


def traiter_html(texte, chemin=""):
    texte = GOOGLE.sub("", texte)
    texte = re.sub(r"(<style[^>]*>)(.*?)(</style>)",
                   lambda m: m.group(1) + traiter_css(m.group(2)) + m.group(3),
                   texte, flags=re.DOTALL | re.IGNORECASE)
    texte = re.sub(r'style="([^"]*)"', lambda m: 'style="' + sans_secours(agrandir(recolorer(m.group(1)))) + '"', texte)
    texte = re.sub(r"(<svg\b.*?</svg>)", lambda m: recolorer(m.group(1)), texte, flags=re.DOTALL)
    texte = re.sub(r"data:image/svg\+xml;base64,([A-Za-z0-9+/=]+)", _data_svg, texte)
    # the kit's 7-petal peony drawn inline (signatures, footers): removed, no doodles (charte 0.5)
    texte = re.sub(r"<svg\b(?:(?!</svg>|<symbol).)*?(?:M62\.7,49\.8|href=\"#peony\")(?:(?!</svg>|<symbol).)*</svg>", "", texte, flags=re.DOTALL)
    # the wordmark in live text: « Papier Pivoine » with « Pivoine » in italic
    texte = re.sub(r"(>\s*)Papier[ \u00a0\u202f]Pivoine(\s*</(?:a|span|b|strong|div|p)>)",
                   r'\1<span class="nl-marque">Papier Pivoine</span>\2', texte)
    # her one-colour drawings: tagged so they can turn cream on the coloured sections
    if DESSINS:
        def _tag(m):
            tag = m.group(0); src = re.search(r'src="([^"]+)"', tag)
            if not src: return tag
            chemin = "/" + re.sub(r"^(?:\.\./|\./|/)+", "", src.group(1).split("?")[0])
            if chemin not in DESSINS: return tag
            if 'class="' in tag: return tag.replace('class="', 'class="nl-dessin ', 1)
            return tag.replace("<img", '<img class="nl-dessin"', 1)
        texte = re.sub(r"<img\b[^>]*>", _tag, texte)
    # a Script accent followed by a word needs a little extra space (its overhang eats the space);
    # before punctuation (« Camélia. ») it doesn't
    def _gap(m):
        return re.sub(r'(</mark>|</em>|</i>|<span class=["\']hl["\']>[^<]*</span>)(\s+)(?=[A-Za-zÀ-ÿ])',
                      r'\1<span class="nl-gap"></span>\2', m.group(0))
    texte = re.sub(r"<h[12]\b.*?</h[12]>", _gap, texte, flags=re.DOTALL)
    # a small sprig above each section label that opens an H2 (her illustration sets, Dec 6, 14:16);
    # the sprig sits inside the label, so it follows the label's own alignment
    texte = re.sub(r'(<(p|div|span) class="(?:eyebrow|kick)(?: [^"]*)?"[^>]*>)(?=[^<]*</\2>\s*<h2)',
                   r'\1<span class="nl-brin" aria-hidden="true"></span><br>', texte)
    # December: the Christmas sprig and the bow, until Wed Jan 6, 2027 (switches by itself)
    if "nl-noel" not in texte and "</head>" in texte:
        texte = texte.replace("</head>", '<script>if(Date.now()<Date.parse("2027-01-07"))document.documentElement.classList.add("nl-noel")</script></head>', 1)
    # signup forms: « Ton prénom » as the first-name example, never the persona (Camélia, Dec 6, 13:58)
    texte = texte.replace('placeholder="Clémence"', 'placeholder="Ton prénom"')
    # social links: only Pinterest and Instagram on the site (Camélia, Dec 7, 20:44)
    texte = re.sub(r'\s*<a href="https://(?:www\.)?(?:tiktok\.com|youtube\.com|facebook\.com|threads\.com|threads\.net)/[^"]*"[^>]*>[^<]*</a>', '', texte)
    texte = re.sub(r',\s*"https://(?:www\.)?(?:tiktok\.com|youtube\.com|facebook\.com|threads\.com|threads\.net)/[^"]*"', '', texte)
    # the book title in Script is never in capitals: « Et si… ? », not « ET SI… ? » (Camélia, Dec 6, 13:34)
    def _titre_script(m):
        return re.sub(r"(<(?:i|em|mark)\b[^>]*>|<span class=[\"']hl[\"'][^>]*>)(\s*)ET([ \u00a0])SI", r"\1\2Et\3si", m.group(0))
    texte = re.sub(r"<h[1-3]\b.*?</h[1-3]>", _titre_script, texte, flags=re.DOTALL)
    texte = re.sub(r"<(mark|span class=[\"']hl[\"'])[^>]*>\s*ET[ \u00a0]SI", lambda m: m.group(0)[:-5] + m.group(0)[-5:].replace("ET", "Et").replace("SI", "si"), texte)
    # « Camélia » in a heading: Script Bold in deep peony (Camélia, Dec 6)
    texte = re.sub(r"(<h[1-3][^>]*>)(.*?)(</h[1-3]>)",
                   lambda m: m.group(1) + re.sub(r"(?<![\w>])Camélia(?![\w<])", '<span class="nl-script">Camélia</span>', m.group(2)) + m.group(3),
                   texte, flags=re.DOTALL)
    texte = poser_logos(texte, chemin)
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
    for nom in ("favicon.svg", "favicon.ico"):
        if (ICI / "marques" / nom).exists():
            shutil.copy2(ICI / "marques" / nom, sortie / "assets" / nom)
            shutil.copy2(ICI / "marques" / nom, sortie / nom)

    for css_file in sortie.rglob("*.css"):
        if css_file.parent == cible:
            continue
        css_file.write_text(traiter_css(css_file.read_text(encoding="utf-8")), encoding="utf-8")
    faites = []
    for page in pages:
        t = page.read_text(encoding="utf-8")
        nt = traiter_html(t, str(page.relative_to(sortie)))
        if nt != t:
            page.write_text(nt, encoding="utf-8"); faites.append(page)
    # Atelier Fleur is the only font, with no backup: a missing file stops the publication
    manquent = [f"atelier-fleur-{s}.woff2" for s in ("regular", "italic", "bold", "bold-italic", "script-regular", "script-bold")
                if not (cible / "polices" / f"atelier-fleur-{s}.woff2").exists()]
    if manquent:
        erreurs.append("nouveau look : Atelier Fleur, seule police du site, n'a pas tous ses fichiers dans "
                       "ajouts/nouveau-look/polices/ (il manque " + ", ".join(manquent) + ")")
    print(f"→ nouveau look : {len(faites)} pages, {n} dessins remplacés, police Atelier Fleur seule")
    return faites
