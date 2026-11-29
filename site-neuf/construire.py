#!/usr/bin/env python3
"""Construit le nouveau site Papier Pivoine dans site-neuf/_public/.

    python3 site-neuf/construire.py

Chaque page de site-neuf/pages/ est un morceau de HTML qui commence par un
commentaire JSON (titre, description…). Le script ajoute l'en-tête, le pied
de page, la typographie française, les données Google, le plan du site, et
vérifie les règles de la marque. S'il trouve un problème, il s'arrête et dit
lequel : rien n'est publié tant que tout n'est pas propre.
"""
import datetime
import html
import json
import re
import shutil
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent
PAGES = RACINE / "pages"
STATIQUE = RACINE / "statique"
SORTIE = RACINE / "_public"
DOMAINE = "https://papierpivoine.fr"
ANNEE = datetime.date.today().year

KIT_FORM = "10255299"
INSTAGRAM = "https://www.instagram.com/papierpivoine/"
TIKTOK = "https://www.tiktok.com/@papierpivoine"
DEVISE = "Pour celles qui ressentent tout et se rechargent au calme"

MENU = [
    ("/atelier/", "L'Atelier"),
    ("/bibliotheque/", "La Bibliothèque"),
    ("/parenthese/", "Cadeau offert"),
    ("/a-propos/", "À propos"),
]
PIED = MENU + [("/questions/", "Questions"), ("/contact/", "Contact")]
LEGAL = [
    ("/mentions-legales/", "Mentions légales"),
    ("/conditions-de-vente/", "Conditions de vente"),
    ("/retours/", "Retours"),
    ("/confidentialite/", "Confidentialité"),
    ("/cookies/", "Cookies"),
]

# Mots interdits par la charte (voix douce, aucune promesse de soin, aucune étiquette).
# Liste tirée du document des textes (« Les mots qu'on n'écrit pas »).
# Une page peut autoriser un mot précis avec "mots_autorises" (ex. le titre Amazon de ET SI… ?).
INTERDITS = [
    r"th[ée]rapi\w*", r"soign\w*", r"gu[ée]ri\w*", r"traiter", r"anxi[ée]t[ée]\w*",
    r"hypersensib\w*", r"introverti\w*", r"les petits cahiers",
    r"\bun[e]? \w+ à la fois", r"\bà la fois\b", r"petit à petit", r"pas à pas", r"page par page",
    r"à (?:ton|son|votre) rythme", r"prendre le temps", r"prends le temps", r"prendre soin de toi",
    r"self-care", r"lâcher prise", r"voyage intérieur", r"se reconnecter à soi", r"bulle de douceur",
    r"parenthèse enchantée", r"dernières pièces", r"offre limitée", r"\bdéfi\b", r"\brecord\b",
    r"performance", r"découvrez", r"plongez", r"laissez-vous", r"fait avec amour", r"magique",
    r"\bunique\b", r"incontournable", r"difficile", r"!",
    "[\U0001F300-\U0001FAFF\u2600-\u27BF]",
]

ERREURS = []
AVERTISSEMENTS = set()
# Pages prévues : un lien vers elles n'est qu'un avertissement tant qu'elles
# ne sont pas construites (construction par étapes).
PREVUES = {"/", "/atelier/personnalisation/", "/atelier/duo-de-poche/", "/bonus-hiver/", "/01/avis/"} | {u for u, _ in PIED} | {u for u, _ in LEGAL}


def erreur(page, message):
    ERREURS.append(f"{page} : {message}")


# ------------------------------------------------------------------ typographie
NNBSP = " "   # espace fine insécable
NBSP = " "    # espace insécable
MOT = r"[0-9A-Za-zÀ-ÖØ-öø-ÿŒœ]"


def typo_texte(t, coupures=True):
    """Typographie française sur un morceau de texte (sans balises)."""
    t = t.replace("...", "…")
    t = re.sub(r"(?<=\w)'|'(?=\w)", "’", t)
    t = re.sub(r"(?<![\w@.-])([Ee])-?mail(s?)\b", r"\1-mail\2", t)
    t = re.sub(r"[  ]+([?!;:»])", NNBSP + r"\1", t)
    t = re.sub(rf"(?<={MOT}|\))([?!;»])", NNBSP + r"\1", t)
    t = re.sub(r"«[  ]*", "«" + NNBSP, t)
    t = re.sub(r"(\d)[ ]+(€|%|g\b|pages\b|jours\b|caractères\b)", r"\1" + NBSP + r"\2", t)
    t = re.sub(r"N°[ ]+", "N°" + NBSP, t)
    t = re.sub(r"(\d)[ ]+(h|cm|min|mm)\b", r"\1" + NBSP + r"\2", t)
    t = re.sub(r"\bh[ ]+(\d)", "h" + NBSP + r"\1", t)
    t = re.sub(r"(\d)[ ]*×[ ]*(\d)", r"\1" + NBSP + "×" + NBSP + r"\2", t)
    t = re.sub(r"(?<=\s)([–—])[ ]", r"\1" + NBSP, t)
    if coupures:
        # Un mot composé ne se coupe jamais en fin de ligne.
        t = re.sub(rf"(?<![\w-])({MOT}+(?:-{MOT}+)+)(?![\w-])", r'<span class="nobr">\1</span>', t)
    return t


SANS_TYPO = {"script", "style", "pre", "code", "textarea", "title"}


def typo_html(source):
    morceaux = re.split(r"(<[^>]+>)", source)
    pile = []
    for i, m in enumerate(morceaux):
        if m.startswith("<"):
            nom = re.match(r"</?\s*([a-zA-Z0-9]+)", m)
            if nom:
                n = nom.group(1).lower()
                if n in SANS_TYPO:
                    if m.startswith("</"):
                        if pile and pile[-1] == n:
                            pile.pop()
                    elif not m.endswith("/>"):
                        pile.append(n)
            # attributs lisibles : alt, title, aria-label, placeholder
            morceaux[i] = re.sub(
                r'\b(alt|title|aria-label|placeholder|content)="([^"]*)"',
                lambda a: f'{a.group(1)}="{typo_texte(a.group(2), coupures=False)}"'
                if a.group(1) != "content" or not a.group(2).startswith(("http", "/", "#", "width"))
                else a.group(0),
                m,
            ) if not pile else m
        elif not pile and m.strip():
            morceaux[i] = typo_texte(m)
    return "".join(morceaux)


# ------------------------------------------------------------------ gabarit
def lien_menu(url, libelle, courant):
    actif = ' aria-current="page"' if courant.startswith(url) else ""
    return f'<li><a href="{url}"{actif}>{libelle}</a></li>'


ICONE_INSTA = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1" fill="currentColor" stroke="none"/></svg>'
ICONE_TIKTOK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M14 3v11.5a3.5 3.5 0 1 1-3.5-3.5"/><path d="M14 3c.4 2.8 2.2 4.6 5 5"/></svg>'


MENTION_OPTIN = "100 % gratuit. Tu recevras aussi ma lettre douce, avec de nouvelles activités à imprimer. Désinscription en un clic, à tout moment."


def formulaire_optin(id_, bouton="Je reçois mon cahier", mention=MENTION_OPTIN, murmure="(Promis, pas de spam.)", prenom=True):
    champ_prenom = f'''<div><label class="visuellement-cache" for="{id_}-prenom">Ton prénom</label>
    <input type="text" id="{id_}-prenom" name="fields[first_name]" placeholder="Ton prénom" autocomplete="given-name" required maxlength="60"></div>''' if prenom else ""
    return f'''<form class="optin" action="https://app.kit.com/forms/{KIT_FORM}/subscriptions" method="post" novalidate>
  <div class="ligne{"" if prenom else " ligne--seule"}">
    {champ_prenom}
    <div><label class="visuellement-cache" for="{id_}-email">Ton adresse e-mail</label>
    <input type="email" id="{id_}-email" name="email_address" placeholder="Ton adresse e-mail" autocomplete="email" inputmode="email" required></div>
  </div>
  <p class="err erreur" role="alert" aria-live="polite"></p>
  <button class="btn" type="submit">{bouton}</button>
  {f'<p class="murmure">{murmure}</p>' if murmure else ""}
  <p class="micro">{mention}</p>
</form>'''


def entete(courant):
    liens = "".join(lien_menu(u, l, courant) for u, l in MENU)
    return f'''<a class="aller-contenu" href="#contenu">Aller au contenu</a>
<header class="entete">
  <div class="enveloppe">
    <a class="marque" href="/" aria-label="Papier Pivoine, retour à l’accueil">
      <img src="/img/logo/logo-horizontal.webp" width="640" height="168" alt="Papier Pivoine">
      <span class="devise">{DEVISE}</span>
    </a>
    <nav class="nav-large" aria-label="Menu principal"><ul>{liens}</ul></nav>
    <details class="menu-mobile">
      <summary aria-label="Ouvrir le menu"><span class="barres" aria-hidden="true"></span>Menu</summary>
      <nav aria-label="Menu principal"><ul>{liens}</ul></nav>
    </details>
  </div>
</header>'''


def pied():
    liens = "".join(f'<li><a href="{u}">{l}</a></li>' for u, l in PIED)
    legaux = "".join(f'<li><a href="{u}">{l}</a></li>' for u, l in LEGAL)
    return f'''<footer class="pied">
  <div class="enveloppe">
    <div class="haut">
      <div>
        <a href="/" aria-label="Papier Pivoine, retour à l’accueil"><img class="logo-pied" src="/img/logo/logo-empile.webp" width="520" height="294" alt="Papier Pivoine" loading="lazy"></a>
        <p class="devise">{DEVISE}</p>
        <div class="reseaux">
          <a href="{INSTAGRAM}" rel="me noopener">{ICONE_INSTA}<span>Instagram</span></a>
          <a href="{TIKTOK}" rel="me noopener">{ICONE_TIKTOK}<span>TikTok</span></a>
        </div>
        <p class="petit note" style="margin-top:6px">@papierpivoine</p>
      </div>
      <div>
        <h2>Ma petite parenthèse, offerte</h2>
        <p class="petit" style="margin-bottom:14px">Dix activités à imprimer.</p>
        {formulaire_optin("pied", bouton="Je la reçois", mention="Gratuit. Tu recevras aussi ma lettre douce. Désinscription en un clic.", murmure="", prenom=False)}
      </div>
    </div>
    <nav aria-label="Pied de page"><ul class="liens-pied">{liens}</ul></nav>
    <ul class="liens-legaux">{legaux}</ul>
    <p class="credits"><span>Illustrations : Crocus Paperi</span><span>© {ANNEE} Papier Pivoine</span><span>Pas de cookies de suivi sur ce site.</span></p>
  </div>
</footer>'''


def balise_jsonld(donnees):
    return '<script type="application/ld+json">' + json.dumps(donnees, ensure_ascii=False, separators=(",", ":")) + "</script>"


ORGANISATION = {
    "@context": "https://schema.org",
    "@type": "Organization",
    "@id": DOMAINE + "/#organisation",
    "name": "Papier Pivoine",
    "url": DOMAINE + "/",
    "logo": DOMAINE + "/img/logo/symbole.webp",
    "slogan": DEVISE,
    "founder": {"@type": "Person", "name": "Camélia Nguyen"},
    "sameAs": [INSTAGRAM, TIKTOK],
}


def ariane_jsonld(ariane, url):
    elements = [{"@type": "ListItem", "position": 1, "name": "Accueil", "item": DOMAINE + "/"}]
    for i, (u, nom) in enumerate(ariane, start=2):
        elements.append({"@type": "ListItem", "position": i, "name": nom, "item": DOMAINE + u})
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": elements}


def ariane_html(ariane):
    items = ['<li><a href="/">Accueil</a></li>']
    for i, (u, nom) in enumerate(ariane):
        if i == len(ariane) - 1:
            items.append(f'<li aria-current="page">{nom}</li>')
        else:
            items.append(f'<li><a href="{u}">{nom}</a></li>')
    return f'<nav class="ariane enveloppe" aria-label="Fil d’Ariane"><ol>{"".join(items)}</ol></nav>'


def page_complete(meta, corps, url):
    titre = meta["titre"]
    desc = meta["description"]
    canon = DOMAINE + url
    og = DOMAINE + meta.get("image", "/img/og/og_defaut.jpg")
    robots = '<meta name="robots" content="noindex">' if meta.get("noindex") else ""
    jsonld = [ORGANISATION] if url == "/" else []
    if meta.get("ariane"):
        jsonld.append(ariane_jsonld(meta["ariane"], url))
        corps = typo_html(ariane_html(meta["ariane"])) + corps
    jsonld += meta.get("jsonld", [])
    t = html.escape(typo_texte(titre, False), quote=True)
    d = html.escape(typo_texte(desc, False), quote=True)
    ogt = html.escape(typo_texte(meta.get("og_titre", titre), False), quote=True)
    ogd = html.escape(typo_texte(meta.get("og_description", desc), False), quote=True)
    return f'''<!doctype html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{t}</title>
<meta name="description" content="{d}">
<link rel="canonical" href="{canon}">
{robots}
<meta name="color-scheme" content="light">
<meta name="theme-color" content="#F5EFE6">
<meta name="format-detection" content="telephone=no">
<link rel="preload" href="/polices/Atelier-Fleur-Script-Bold.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/polices/Atelier-Fleur-Regular.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/site.css">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon-180.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="website">
<meta property="og:locale" content="fr_FR">
<meta property="og:site_name" content="Papier Pivoine">
<meta property="og:title" content="{ogt}">
<meta property="og:description" content="{ogd}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{og}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<script>document.documentElement.classList.add("js")</script>
{"".join(balise_jsonld(j) for j in jsonld)}
</head>
<body{(' class="' + meta["classe"] + '"') if meta.get("classe") else ""}>
{typo_html(entete(url))}
<main id="contenu">
{corps}
</main>
{typo_html(pied())}
<script src="/js/site.js" defer></script>
</body>
</html>
'''


# ------------------------------------------------------------------ vérifications
def texte_visible(h):
    h = re.sub(r"<(script|style)\b.*?</\1>", " ", h, flags=re.S | re.I)
    return html.unescape(re.sub(r"<[^>]+>", " ", h))


def verifier_page(url, meta, rendu):
    if len(meta["titre"]) > 60:
        erreur(url, f"titre trop long ({len(meta['titre'])} > 60) : {meta['titre']}")
    if not 50 <= len(meta["description"]) <= 155:
        erreur(url, f"description de {len(meta['description'])} caractères (50 à 155)")
    visible = texte_visible(rendu) + " " + meta["titre"] + " " + meta["description"]
    autorises = meta.get("mots_autorises", [])
    for motif in INTERDITS:
        for trouve in re.finditer(motif, visible, re.I):
            if trouve.group(0).lower() not in autorises:
                erreur(url, f"mot ou tournure à éviter : « {trouve.group(0)} »")
    if len(re.findall(r"<h1\b", rendu)) != 1:
        erreur(url, "il faut exactement un titre <h1>")
    for img in re.findall(r"<img\b[^>]*>", rendu):
        for attr in ("alt=", "width=", "height="):
            if attr not in img:
                erreur(url, f"image sans {attr[:-1]} : {img[:90]}")


def verifier_liens(urls):
    for fichier in SORTIE.rglob("*.html"):
        contenu = fichier.read_text(encoding="utf-8")
        page = "/" + str(fichier.relative_to(SORTIE)).replace("index.html", "")
        for lien in re.findall(r'(?:href|src)="(/[^"#?]*)', contenu):
            cible = SORTIE / lien.lstrip("/")
            if lien.endswith("/"):
                cible = cible / "index.html"
            if not cible.exists():
                if lien in PREVUES:
                    AVERTISSEMENTS.add(f"page pas encore construite : {lien}")
                else:
                    erreur(page, f"lien cassé vers {lien}")



# ------------------------------------------------------------------ données produits
DONNEES = RACINE / "donnees"
PRODUCTION = "--production" in sys.argv


def charger(famille):
    produits = {}
    for f in sorted((DONNEES / famille).glob("*.json")):
        d = json.loads(f.read_text(encoding="utf-8"))
        d["slug"] = f.stem
        d["famille_site"] = famille
        d["url"] = f"/{famille}/{f.stem}/"
        produits[f.stem] = d
    return dict(sorted(produits.items(), key=lambda kv: kv[1].get("ordre", 99)))


ATELIER = charger("atelier")
BIBLIOTHEQUE = charger("bibliotheque")
PREVUES |= {d["url"] for d in [*ATELIER.values(), *BIBLIOTHEQUE.values()]}


def prix(v):
    return (f"{v:.2f}".replace(".", ",") if v % 1 else str(int(v))) + " €"


def amazon(d):
    return f"https://www.amazon.fr/dp/{d['asin']}"


def bouton_amazon(d, classe="btn btn--foret"):
    return (f'<a class="{classe}" href="{amazon(d)}" target="_blank" rel="noopener">Voir sur Amazon'
            '<span class="visuellement-cache"> (s’ouvre dans un nouvel onglet)</span></a>')


def carte(cle):
    famille, slug = cle.split("/")
    d = (ATELIER if famille == "atelier" else BIBLIOTHEQUE)[slug]
    img = d["image"]
    if famille == "atelier":
        h = round(480 * d["image_h"] / d["image_l"])
        classe = "etiquette--miel" if d["format"] == "A6" else "etiquette--sauge"
        etiq = f'<span class="etiquette {classe}">{d["format"]} · {d["pages"]} pages</span>'
        titre = d.get("nom_carte", f'{d["nom"]} {d["numero"]}')
        bas = f'<span class="prix">{prix(d["prix"])}</span><span class="etiquette etiquette--bientot">Bientôt</span>'
    else:
        h = 720
        etiq = f'<span class="etiquette etiquette--poudre">Livre · {d["pages"]} pages</span>'
        titre = d["nom"]
        bas = bouton_amazon(d, "lien-amazon")
    return f'''<article class="carte-produit">
  <div class="visuel"><img src="{img}-480.webp" width="480" height="{h}" alt="{html.escape(d["alt"])}" loading="lazy"></div>
  {etiq}
  <h3><a class="lien-carte" href="{d["url"]}">{titre}</a></h3>
  <p class="petit">{d["ligne"]}</p>
  <div class="bas">{bas}</div>
</article>'''


def inclusions(corps):
    corps = re.sub(r"<!--@optin (\S+)-->", lambda m: formulaire_optin(m.group(1)), corps)
    corps = re.sub(r"<!--@cartes (.*?)-->", lambda m: "\n".join(carte(c) for c in m.group(1).split()), corps)
    if PRODUCTION:
        corps = re.sub(r"<!--brouillon-->.*?<!--/brouillon-->", "", corps, flags=re.S)
    return corps


# ------------------------------------------------------------------ construction
def lire_page(chemin):
    brut = chemin.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--(.*?)-->", brut, re.S)
    if not m:
        sys.exit(f"{chemin} : il manque le commentaire JSON au début")
    meta = json.loads(m.group(1))
    return meta, brut[m.end():]


def url_de(chemin):
    rel = chemin.relative_to(PAGES).with_suffix("")
    parts = list(rel.parts)
    if parts[-1] == "index":
        parts = parts[:-1]
    return "/" + "/".join(parts) + ("/" if parts else "")


def construire():
    if SORTIE.exists():
        shutil.rmtree(SORTIE)
    shutil.copytree(STATIQUE, SORTIE)
    urls = []
    for chemin in sorted(PAGES.rglob("*.html")):
        meta, corps = lire_page(chemin)
        url = meta.get("url") or url_de(chemin)
        rendu = page_complete(meta, typo_html(inclusions(corps)), url)
        verifier_page(url, meta, rendu)
        dest = SORTIE / (url.strip("/") + "/index.html" if url != "/" else "index.html")
        if url.endswith(".html"):
            dest = SORTIE / url.lstrip("/")
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(rendu, encoding="utf-8")
        if not meta.get("noindex"):
            urls.append(url)
    verifier_liens(urls)
    plan = "".join(f"<url><loc>{DOMAINE}{u}</loc></url>" for u in urls)
    (SORTIE / "sitemap.xml").write_text(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{plan}</urlset>\n',
        encoding="utf-8")
    (SORTIE / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {DOMAINE}/sitemap.xml\n", encoding="utf-8")
    for a in sorted(AVERTISSEMENTS):
        print("· " + a)
    if ERREURS:
        print("\n".join("✗ " + e for e in ERREURS))
        sys.exit(f"\n{len(ERREURS)} problème(s) à corriger avant publication.")
    print(f"✓ {len(urls)} page(s) indexable(s) construite(s) dans {SORTIE}")


if __name__ == "__main__":
    construire()
