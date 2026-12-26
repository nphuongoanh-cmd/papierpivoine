"""Refonte de papierpivoine.fr : le look clair et douillet de « Ma petite parenthèse » (déc. 2026).

Camélia, 8 déc. 2026, 23 h 39 : « re-design my website to a pretty, aesthetic, visually appealing and
pleasing one that converts viewers to buyers or newsletter subscribers ». Ses réponses (9 déc.) :
« Light and cosy, like your freebie » · « Freebie pages yes, site decoration no » (les pages du cahier
montrent ses dessins ; la décoration du site vient de HYGGE, Folky Foliage, Sweet Doodles et de ses doodles,
jamais de Fun Flowers) · « Freebie, books, journal » pour l'accueil · « Show them with a waiting list »
pour la lettre papier et les cahiers faits main.

Ce module, appelé par corriger-site.py :
  - construire() écrit les pages neuves dans _site/ (accueil, /parenthese/ et ses pages merci et
    téléchargement, /atelier/ quand ses deux formulaires Kit existent), avec l'en-tête et le pied de page
    de /apropos/, et copie leurs images et les trois PDF du cahier ;
  - finaliser() écrit refonte.css, met la feuille des pages neuves après celle du nouveau look, et pose
    le nouveau menu et la colonne « Découvrir » du pied de page sur toutes les pages.
Les textes du cahier viennent de sa page « Ma petite parenthèse » (zip du 6 déc.), avec les trois
corrections de STRATEGIE (réponses 80 et 91 à 93) : pas de fichiers de polices de bureau, « ma newsletter »,
et la ligne « je lis tout » remplacée dans les PDF par sa phrase « Ça me fait toujours plaisir de te lire. »
13 déc. 2026 : sa nouvelle version du cahier (illustrations de Julia Dreams, plus aucun dessin Fun Flowers) :
nouvelles pages, nouveaux PDF (la même correction de la p. 15, titres propres), « L'heure du thé » devient
« Théière, tasse, pichet et citron. », et le crédit « Illustrations du cahier : Julia Dreams » sous les pages.
Le soir même, à sa demande (« Remove this kind of mentions: « je lis tout, avec une tisane » ») :
« Cinq minutes, une tisane, un crayon. » retiré de la page de téléchargement.
"""
import datetime
import html
import json
import re
import shutil
from pathlib import Path
from urllib.parse import quote

RACINE = Path(__file__).resolve().parent.parent
ICI = RACINE / "ajouts" / "refonte"
CSS_URL = "/assets/nl/refonte.css"
SITE = "https://papierpivoine.fr"

# ── Formulaires Kit ───────────────────────────────────────────────────────────
KIT_PARENTHESE = "10255299"   # formulaire « Ma petite parenthèse » (numéro de sa page du 6 déc.)
KIT_SEMAINE = "10001703"      # formulaire de la semaine offerte (celui de /semaine-offerte/)
# La trêve des confiseuses (Camélia, 18 déc. 2026 : « create a quick, short and easy sign-up page on papierpivoine.fr
# (but not show it on the main website) with a signup formula in Kit », en disant clairement que l'inscription ajoute
# à sa newsletter). Formulaire Kit 10351972, copie de celui de la parenthèse : double opt-in, /treve/merci/ après
# l'inscription, /treve/telechargement/ après le clic dans l'e-mail. Les trois pages sont en noindex, hors du menu,
# du pied de page, de l'accueil, de /liens/ et du sitemap ; la pop-up « La lettre » ne s'y ouvre pas.
KIT_TREVE = "10351972"
TREVE = ICI / "treve"                                   # son livret, tel qu'elle l'a envoyé le 18 déc.
TREVE_PDF = "La-treve-des-confiseuses_livret-A4.pdf"
SEMAINE = ICI / "semaine"                               # la semaine offerte de Mental Léger (24 déc. 2026)
SEMAINE_PDF = "Mental-Leger_semaine-offerte.pdf"        # ce nom ne change jamais : des e-mails déjà envoyés l'ouvrent
SEMAINE_A4 = "Mental-Leger_semaine-offerte_A4-a-relier.pdf"          # 25 déc. 2026 : à imprimer et à relier
SEMAINE_LIVRET = "Mental-Leger_semaine-offerte_livret-A5.pdf"        # à imprimer, à plier et à agrafer
SEMAINE_GUIDE = "Mental-Leger_semaine-offerte_livret-A5_guide.pdf"   # deux pages : le pliage et les agrafes
SEMAINE_FICHIERS = (SEMAINE_PDF, SEMAINE_A4, SEMAINE_LIVRET, SEMAINE_GUIDE)
SEMAINE_ADRESSE = "/semaine-offerte/telechargement/"
T = "/assets/rf/treve/la-treve-des-confiseuses-{}.webp"  # la couverture et deux pages, tirées du livret
# Camélia, 18 déc., 13:32 : « Yes, please » à la trêve en première carte de /liens/ (sa bio Instagram) jusqu'au
# 31 décembre. Le site se reconstruit chaque matin (6 h 07, heure de Paris) : la carte part seule le 1er janvier.
TREVE_LIENS_JUSQUA = datetime.date(2026, 12, 31)
# Camélia, 23 déc. 2026 : la trêve n'est offerte que du 25 au 31 décembre. Le 1er janvier à minuit, heure de Paris,
# /treve/ ne donne plus le livret : un script de la page montre treve_finie() à la place du formulaire, puis la
# publication du matin (6 h 07) ne construit plus qu'elle. L'adresse répond toujours (légendes, YouTube, Stories),
# /treve/telechargement/ et le PDF restent en ligne pour celles qui se sont inscrites, et rien ne change dans Kit :
# une inscription du 31 au soir se confirme encore le 1er janvier.
TREVE_FERME_A = "2027-01-01T00:00:00+01:00"
# Camélia, 9 déc. : de 15 h au soir, ce formulaire envoyait encore la semaine offerte, et le site offrait
# la semaine offerte à la place du cahier (True). Depuis 18 h 48, Kit livre le cahier (page de téléchargement
# après la confirmation, puis l'e-mail « Ta petite parenthèse est là »), donc False, après son oui de 18 h 54.
# True remettrait la semaine offerte partout où le site offre le cahier (accueil, /liens/, « Ton cadeau », pied de page).
PARENTHESE_EN_PAUSE = False
SEMAINE_COUV = "/assets/rf/semaine/semaine-offerte-couverture.webp"
SEMAINE_MAQUETTE = "/assets/pp-2026/img/mental-leger-semaine-offerte.webp"
SEMAINE_TEXTE = ("Cinq jours pour vider ta tête, trier ce qui pèse et revenir au calme, cinq ou dix minutes chacun. "
                 "23 pages à imprimer ou à remplir à l'écran, dans ta boîte mail tout de suite.")
# Listes d'attente de L'Atelier : à remplir avec les numéros des deux formulaires créés dans Kit.
# Tant qu'ils sont vides, /atelier/ n'est pas publiée et n'apparaît ni dans le menu ni ailleurs.
KIT_ATTENTE_CAHIERS = ""
KIT_ATTENTE_LETTRE = ""
ATELIER_EN_LIGNE = bool(KIT_ATTENTE_CAHIERS and KIT_ATTENTE_LETTRE)
APERCU = False                # True : construit aussi /atelier/ pour une capture d'écran (jamais publié ainsi)
# « Le carnet de celle qui ressent tout » passe à bien plus tard en 2027 (Camélia, 19 déc. 2026, 23:26 : « Let's
# remove this from all the relevant pages of both website »). Son bloc « Bientôt » de l'accueil, sur la bande forêt,
# et sa carte de /liens/ restent ici, éteints (False). Leur texte dit encore « en janvier » : à revoir le jour où il revient.
CARNET_BIENTOT = False

NBSP, NNBSP = " ", " "
E = html.escape


# ── Typographie française, sur le texte seulement (jamais dans les balises) ──
def _typo_texte(t):
    t = t.replace("'", "’")
    t = re.sub(r"[  ]([?!;:])", NNBSP + r"\1", t)
    t = re.sub(r"«[  ]?", "«" + NBSP, t)
    t = re.sub(r"[  ]?»", NBSP + "»", t)
    t = re.sub(r"(\d) (€|%|min\b|pages\b|Mo\b)", r"\1" + NBSP + r"\2", t)
    t = re.sub(r"\be-mail(s?)\b", r'<span class="nw">e-mail\1</span>', t)
    return t


def typo(fragment):
    morceaux = re.split(r"(<[^>]+>)", fragment)
    return "".join(m if m.startswith("<") else _typo_texte(m) for m in morceaux)


# Les mots des lectrices et des créatrices restent tels qu'elles les ont écrits : brut() les met
# de côté pendant typo() (un commentaire HTML que typo() ne touche pas), page() les remet après.
BRUTS = []


def brut(fragment):
    BRUTS.append(fragment)
    return f"<!--brut-{len(BRUTS) - 1}-->"


def _debrut(t):
    return re.sub(r"<!--brut-(\d+)-->", lambda m: BRUTS[int(m.group(1))], t)


# ── Les données ───────────────────────────────────────────────────────────────
P = "/assets/rf/parenthese/ma-petite-parenthese-p{}.webp"
D = "/assets/rf/dessins/{}.webp"

ACTIVITES = [  # ses dix activités, mot pour mot (sa page du 6 déc.)
    ("03", "decouvrir", "Se découvrir", "Quelle parenthèse es-tu ?", "Six questions, quatre résultats, aucun mauvais.", "5 min"),
    ("05", "jouer", "Jouer", "Les petites douceurs", "Douze mots cachés dans une grille : tisane, plaid, bougie…", "10 min"),
    ("06", "colorier", "Colorier", "Mon petit jardin", "Les couleurs de ton humeur du jour.", "sans chrono"),
    ("07", "ecrire", "Écrire", "Cinq petites joies", "Cinq moments de ta semaine qui t'ont fait du bien, même minuscules.", "5 min"),
    ("08", "jouer", "Jouer", "Tu préfères… ?", "Version cocon : réponds sans trop réfléchir.", "3 min"),
    ("09", "ecrire", "Écrire", "Je garde, je laisse", "Ce qui t'a nourrie, et ce que tu poses là, sans regret.", "10 min"),
    ("10", "jouer", "Jouer", "Le sudoku tout doux", "Niveau facile, promis.", "15 min"),
    ("11", "jouer", "Jouer", "Le chemin du thé", "Un labyrinthe qui finit par une tasse de thé.", "5 min"),
    ("12", "colorier", "Colorier", "L'heure du thé", "Théière, tasse, pichet et citron.", "sans chrono"),  # sa nouvelle version, 13 déc.
    ("13", "ecrire", "Écrire", "Ma matinée idéale", "Ta matinée parfaite, sans contrainte ni horaire.", "10 min"),
]

LIVRES = {  # textes du site (1er nov. 2026, SITE_PAPIERPIVOINE), couvertures du site
    "hiver": dict(url="/mon-cocon-d-hiver/", titre="Mon cocon d'hiver", pour="Pour les mois froids",
                  ligne="L'hiver te demande un peu plus qu'aux autres ?", aparte="(les deux cocons, un par saison)",
                  img="/assets/pp-2026/img/carnet-mon-cocon-d-hiver.webp",
                  alt="Couverture du carnet Mon cocon d’hiver : une femme écrit sur un canapé vert, un chat et un chien endormis à ses pieds"),
    "automne": dict(url="/le-cocon-dautomne/", titre="Le cocon d'automne", pour="Pour la saison des plaids",
                    ligne="Un carnet bien-être pour celles qui ressentent tout un peu fort.", aparte="(et Bao dort sur neuf pages)",
                    img="/assets/pp-2026/img/carnet-le-cocon-d-automne.webp",
                    alt="Couverture du carnet Le cocon d’automne : une femme lit sur un canapé vert, un chat et un chien endormis à ses pieds"),
    "etsi": dict(url="/et-si/", titre="ET SI… ?", titre_script="Et si… ?", pour="Pour une tête qui pense trop",
                 ligne="Une page pour sortir les « et si… » de ta tête.", aparte="(pour toi, ou pour l'amie qui pense trop)",
                 img="/assets/pp-2026/img/carnet-et-si.webp",
                 alt="Couverture du cahier ET SI… ? : une femme les yeux fermés, des nuages « et si… ? » au-dessus de sa tête, sur fond framboise"),
}


def ordre_livres(jour=None):
    """Le carnet de la saison d'abord : l'hiver de décembre à mars, l'automne de septembre à novembre."""
    mois = (jour or datetime.date.today()).month
    if mois in (12, 1, 2, 3):
        return ["hiver", "automne", "etsi"]
    return ["automne", "hiver", "etsi"]


# ── Petits morceaux ───────────────────────────────────────────────────────────
# the bullet: a small flower from « 80 Sweet Little Illustrations » (bought), in sage
COCHE = '<img class="rf-puce" src="/assets/rf/dessins/fleur-puce.webp" width="96" height="82" alt="">'


def brin():
    return '<span class="nl-brin" aria-hidden="true"></span>'


def surtitre(texte, avec_brin=True):
    return f'<p class="rf-sur">{brin() + "<br>" if avec_brin else ""}{texte}</p>'


def formulaire(ident, bouton="Je reçois mon cahier", kit=KIT_PARENTHESE, note=None, classe=""):
    note = note if note is not None else (
        "<b>100 % gratuit.</b> Tu recevras aussi ma newsletter, avec de nouvelles activités à imprimer "
        "et un petit mot de moi. Désinscription en un clic, à tout moment.")
    return f'''<form class="rf-form {classe}" id="{ident}" action="https://app.kit.com/forms/{kit}/subscriptions" method="post" novalidate>
  <div class="rf-champs">
    <label class="rf-champ"><span class="rf-lbl">Ton prénom</span><input name="fields[first_name]" type="text" autocomplete="given-name" autocapitalize="words" placeholder="Ton prénom" required></label>
    <label class="rf-champ"><span class="rf-lbl">Ton adresse e-mail</span><input name="email_address" type="email" inputmode="email" autocomplete="email" autocapitalize="none" spellcheck="false" placeholder="Ton adresse e-mail" required></label>
  </div>
  <button class="rf-btn rf-btn-plein" type="submit">{bouton} <span aria-hidden="true">→</span></button>
  <p class="rf-err" role="alert" aria-live="polite"></p>
  <p class="rf-micro">{note}</p>
</form>'''


SCRIPT_FORMULAIRES = """<script>
document.querySelectorAll("form.rf-form").forEach(function (f) {
  f.addEventListener("submit", function (ev) {
    var p = f.querySelector("[name='fields[first_name]']"), e = f.querySelector("[name=email_address]"), err = f.querySelector(".rf-err");
    err.textContent = "";
    if (!p.value.trim()) { err.textContent = "Il manque ton pr\\u00e9nom\\u202f: c\\u2019est pour savoir comment t\\u2019appeler."; p.focus(); ev.preventDefault(); return; }
    if (!/^[^\\s@]+@[^\\s@]+\\.[^\\s@]+$/.test(e.value.trim())) { err.textContent = "Il manque quelque chose dans ton adresse e-mail\\u202f: elle ressemble \\u00e0 prenom@exemple.fr."; e.focus(); ev.preventDefault(); return; }
    if (f.dataset.sent) { ev.preventDefault(); return; }
    f.dataset.sent = "1";
    var b = f.querySelector("button"); b.textContent = "Un instant\\u2026"; b.setAttribute("aria-busy", "true");
  });
});
</script>"""


def eventail(petit=False):
    return f'''<div class="rf-eventail{' rf-eventail-petit' if petit else ''}" aria-hidden="true">
  <img class="rf-e3" src="{P.format('05')}" width="520" height="739" alt="">
  <img class="rf-e2" src="{P.format('03')}" width="520" height="739" alt="">
  <img class="rf-e1" src="{P.format('01')}" width="720" height="1023" alt="">
  <span class="rf-badge"><span class="rf-badge-s">offert</span><span class="rf-badge-c">10 activités</span></span>
</div>'''


def coches():
    items = ["Un cahier de 20 pages, prêt à imprimer chez toi",
             "Un quiz tout doux : « Quelle parenthèse es-tu ? »",
             "Un guide illustré pour en faire un vrai petit livret"]
    return '<ul class="rf-coches">' + "".join(f"<li>{COCHE}<span>{i}</span></li>" for i in items) + "</ul>"


def cartes_pages(avec_texte):
    out = []
    for n, cle, cat, titre, texte, temps in ACTIVITES:
        out.append(f'''<li class="rf-pg">
  <span class="rf-pg-img"><img src="{P.format(n)}" width="520" height="739" alt="Page du cahier : {E(titre.replace("'", "’"))}" loading="lazy"></span>
  <span class="rf-chip rf-chip-{cle}">{cat}</span>
  <span class="rf-pg-t">{titre}</span>
  {f'<span class="rf-pg-d">{texte}</span>' if avec_texte else ''}
  <span class="rf-pg-m">{temps}</span>
</li>''')
    return "\n".join(out)


COMPTES = ('<ul class="rf-comptes"><li><b>3</b> pages pour écrire</li><li><b>2</b> coloriages</li>'
           '<li><b>4</b> jeux</li><li><b>1</b> quiz pour te découvrir</li></ul>')


def carte_livre(cle):
    l = LIVRES[cle]
    return f'''<article class="rf-livre">
  <a class="rf-livre-couv" href="{l['url']}"><img src="{l['img']}" width="600" height="900" alt="{E(l['alt'])}" loading="lazy"></a>
  <p class="rf-livre-pour">{l['pour']}</p>
  <h3 class="rf-livre-t"><a href="{l['url']}">{l['titre']}</a></h3>
  <p class="rf-livre-l">{l['ligne']}</p>
  <p class="rf-aparte">{l['aparte']}</p>
  <p class="rf-livre-prix">14,95 € · broché, sur Amazon</p>
  <a class="rf-btn rf-btn-trait" href="{l['url']}">Découvrir le carnet</a>
</article>'''


def hero_semaine():
    """Le haut de l'accueil pendant la pause du cahier : la semaine offerte, ses mots d'avant le 9 déc."""
    return f'''<section class="rf-sec rf-hero rf-creme" id="cadeau">
  <div class="rf-wrap rf-hero-grille">
    <div class="rf-hero-txt">
      <h1 class="rf-devise">Pour celles qui <span class="rf-s">ressentent tout</span> et se rechargent au calme.</h1>
      <p class="rf-sur rf-sur-hero">Un cadeau pour toi · gratuit</p>
      <p class="rf-titre rf-titre-grand" role="heading" aria-level="2">Ta première semaine d'écriture <span class="rf-s">douce</span></p>
      <p class="rf-lead">{SEMAINE_TEXTE}</p>
      {formulaire("rf-f1", "Je reçois ma semaine", KIT_SEMAINE)}
    </div>
    <div class="rf-hero-img"><img class="rf-hero-maquette" src="{SEMAINE_MAQUETTE}" width="1200" height="882" alt="La première semaine de Mental Léger : la couverture et deux pages"></div>
  </div>
</section>'''


def bande_semaine():
    """La dernière boîte d'inscription de l'accueil pendant la pause du cahier (même ancre #inscription)."""
    return f'''<section class="rf-sec rf-creme" id="inscription">
  <div class="rf-wrap">
    <div class="rf-bande">
      <div class="rf-bande-txt">
        {surtitre("La première semaine, offerte", False)}
        <h2 class="rf-titre">Ta première semaine d'écriture <span class="rf-s">douce</span></h2>
        <p class="rf-lead">23 pages à imprimer ou à remplir à l'écran, dans ta boîte mail tout de suite.</p>
        {formulaire("rf-f2", "Je reçois ma semaine", KIT_SEMAINE)}
      </div>
      <div class="rf-bande-img" aria-hidden="true">
        <img src="{SEMAINE_COUV}" width="360" height="506" alt="" loading="lazy">
        <img class="rf-bande-brin" src="{D.format('branche')}" width="500" height="761" alt="" loading="lazy">
      </div>
    </div>
  </div>
</section>'''


def bande_finale(ident="rf-f2", titre='Ta <span class="rf-s">parenthèse</span> t\'attend.',
                 texte="Dix activités douces, un quiz pour te découvrir, et un guide pour en faire un vrai petit livret."):
    return f'''<section class="rf-sec rf-creme" id="inscription">
  <div class="rf-wrap">
    <div class="rf-bande">
      <div class="rf-bande-txt">
        {surtitre("Ma petite parenthèse", False)}
        <h2 class="rf-titre">{titre}</h2>
        <p class="rf-lead">{texte}</p>
        {formulaire(ident)}
      </div>
      <div class="rf-bande-img" aria-hidden="true">
        <img src="{P.format('01')}" width="720" height="1023" alt="" loading="lazy">
        <img class="rf-bande-brin" src="{D.format('branche')}" width="500" height="761" alt="" loading="lazy">
      </div>
    </div>
  </div>
</section>'''


# ── Pages ─────────────────────────────────────────────────────────────────────
def tete(titre, description, chemin, image, robots=False, jsonld=None):
    url = SITE + chemin
    lignes = [
        "<!doctype html>", '<html lang="fr"><head>',
        '<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>{E(titre)}</title>",
        f'<meta name="description" content="{E(description)}">',
        '<meta name="robots" content="noindex">' if robots else f'<link rel="canonical" href="{url}">',
        '<meta property="og:type" content="website"><meta property="og:site_name" content="Papier Pivoine">',
        f'<meta property="og:title" content="{E(titre)}"><meta property="og:description" content="{E(description)}">',
        f'<meta property="og:url" content="{url}"><meta property="og:image" content="{SITE}{image}">',
        '<meta property="og:image:width" content="1200"><meta property="og:image:height" content="630">',
        '<meta property="og:locale" content="fr_FR"><meta name="twitter:card" content="summary_large_image">',
        '<link rel="icon" type="image/png" sizes="48x48" href="/assets/favicon-48.png">',
        '<link rel="icon" type="image/png" sizes="512x512" href="/assets/favicon.png">',
        '<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">',
        '<link rel="stylesheet" href="/assets/pp-2026/site.css">',
        f'<link rel="stylesheet" href="{CSS_URL}">',
    ]
    if jsonld:
        lignes.append('<script type="application/ld+json">' + json.dumps(jsonld, ensure_ascii=False).replace("</", "<\\/") + "</script>")
    lignes.append("</head>")
    return "\n".join(lignes)


ORGA = {"@type": "Organization", "@id": f"{SITE}/#organization", "name": "Papier Pivoine", "url": f"{SITE}/",
        "logo": {"@type": "ImageObject", "url": f"{SITE}/assets/favicon.png"},
        "founder": {"@id": f"{SITE}/#camelia"},
        "sameAs": ["https://fr.pinterest.com/papierpivoine/", "https://www.instagram.com/papierpivoine/"]}
CAMELIA = {"@type": "Person", "@id": f"{SITE}/#camelia", "name": "Camélia Nguyen", "alternateName": "Camélia",
           "url": f"{SITE}/apropos/", "worksFor": {"@id": f"{SITE}/#organization"}}


def page(classe, titre, description, chemin, image, corps, en_tete, pied, robots=False, jsonld=None, script=""):
    return (tete(titre, description, chemin, image, robots, jsonld) +
            f'\n<body class="rf {classe}">\n{en_tete}\n<main id="contenu">\n{_debrut(typo(corps))}\n</main>\n{pied}\n'
            f"{SCRIPT_FORMULAIRES}\n{script}\n</body></html>\n")


SCRIPT_COPIER = """<script>
document.querySelectorAll("[data-copier]").forEach(function (b) {
  b.addEventListener("click", function () {
    var t = b.getAttribute("data-copier");
    (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(function () { b.textContent = "Lien copi\\u00e9"; }, function () { window.prompt("Copie ce lien\\u202f:", t); });
  });
});
</script>"""


def accueil(en_tete, pied):
    livres = ordre_livres()
    hero = hero_semaine() if PARENTHESE_EN_PAUSE else f'''<section class="rf-sec rf-hero rf-creme" id="cadeau">
  <div class="rf-wrap rf-hero-grille">
    <div class="rf-hero-txt">
      <h1 class="rf-devise">Pour celles qui <span class="rf-s">ressentent tout</span> et se rechargent au calme.</h1>
      <p class="rf-sur rf-sur-hero">Un cadeau pour toi · gratuit</p>
      <p class="rf-titre rf-titre-hero" role="heading" aria-level="2">Ma petite parenthèse</p>
      <p class="rf-lead">Dix activités à imprimer pour souffler un peu, quand ta tête a besoin de calme. Écrire, colorier, jouer, un petit quiz : sans écran, sans score.</p>
      {coches()}
      {formulaire("rf-f1")}
      <p class="rf-hero-lien"><a class="rf-lien" href="/parenthese/#pages">Tout voir en détail</a></p>
    </div>
    <div class="rf-hero-img">{eventail()}</div>
  </div>
</section>'''
    bientot = f'''<section class="rf-sec rf-foret" id="bientot">
  <div class="rf-wrap rf-duo">
    <div class="rf-duo-img rf-bientot-img">
      <img src="{D.format('carnet-ouvert-creme')}" width="900" height="909" alt="" loading="lazy">
      <span class="rf-badge rf-badge-bientot" aria-hidden="true"><span class="rf-badge-s">bientôt</span><span class="rf-badge-c">janvier</span></span>
    </div>
    <div class="rf-duo-txt">
      {surtitre("Bientôt · un nouveau carnet")}
      <h2 class="rf-titre">Le carnet de celle qui <span class="rf-s">ressent tout</span></h2>
      <p class="rf-lead">C'est un journal guidé, avec 52 jeux d'écriture douce rangés par saison, pour se recharger au calme. Les jeux sont souvent joyeux et parfois un peu plus profonds, et aucun n'est obligatoire.</p>
      <p>Il arrive en janvier, à 14,95 €. Je l'annoncerai d'abord dans ma newsletter.</p>
      <p><a class="rf-btn rf-btn-plein" href="#inscription">Je veux être prévenue <span aria-hidden="true">→</span></a></p>
    </div>
  </div>
</section>
''' if CARNET_BIENTOT else ""
    corps = f'''
{hero}

<section class="rf-sec rf-sable" id="carnets">
  <div class="rf-wrap">
    <div class="rf-tete">
      {surtitre("La Bibliothèque")}
      <h2 class="rf-titre">Mes <span class="rf-s">carnets</span> d'activités</h2>
      <p class="rf-lead">Dans chaque carnet, des pages d'écriture guidées pour poser ce que tu ressens, et autour, des coloriages, des jeux et de petits tests pour les soirs où écrire te semble trop. Tu les ouvres pour le plaisir, un dimanche de pluie ou à la pause déjeuner. Pour toi, ou pour l'amie qui ressent tout.</p>
    </div>
    <div class="rf-livres">
{"".join(carte_livre(c) for c in livres)}
    </div>
    <p class="rf-centre"><a class="rf-lien" href="/activites/">Par où commencer ? Voir les trois carnets</a></p>
  </div>
</section>
{avis_accueil()}
{bientot}
<section class="rf-sec rf-creme">
  <div class="rf-wrap rf-duo rf-duo-inverse">
    <div class="rf-duo-txt">
      {surtitre("Un petit mot")}
      <h2 class="rf-titre">Moi, c'est <span class="rf-s">Camélia</span></h2>
      <p>Je suis hypersensible et introvertie, les deux. Des livres de développement perso, j'en ai acheté et commencé plusieurs dizaines. J'en ai fini certains, pas d'autres, et au final je ne sais pas si j'en ai vraiment appliqué quelque chose sur le long terme. J'avais envie de jouer, pas de « travailler sur moi ».</p>
      <p>Alors j'ai fait ces pages pour moi d'abord, avec Bao endormi à côté de mon carnet.</p>
      <p><a class="rf-btn rf-btn-trait" href="/apropos/">Mon histoire</a></p>
    </div>
    <div class="rf-duo-img"><img src="{D.format('theiere')}" width="700" height="724" alt="" loading="lazy"></div>
  </div>
</section>

<section class="rf-sec rf-sable">
  <div class="rf-wrap">
    <div class="rf-tete">
      {surtitre("Ma newsletter")}
      <h2 class="rf-titre">Ce qu'elles en <span class="rf-s">disent</span></h2>
    </div>
    <div class="rf-mots">
      <figure class="rf-mot"><blockquote>« Merci pour tes newsletters qui sont de réelles bouffées d'air frais. J'aimais déjà écrire et je tenais mon journal de pensée mais là c'est encore mieux avec les sujets que tu abordes. Merci du fond du cœur. »</blockquote><figcaption>Virginie</figcaption></figure>
      <figure class="rf-mot"><blockquote>« J'adore vraiment vos mails et vos écrits, j'en ai déjà réalisé plusieurs et avec un retour en arrière sur mes écrits cela m'a permis de réaliser beaucoup de choses. »</blockquote><figcaption>Nathalie</figcaption></figure>
      <figure class="rf-mot rf-mot-seul"><blockquote>« {mot_sondage("bonheur")} »</blockquote><figcaption>Une lectrice</figcaption></figure>
    </div>
    <p class="rf-note">Quelques-uns des mots que j'ai reçus, recopiés{NBSP}tels{NBSP}quels.</p>
  </div>
</section>

{bande_semaine() if PARENTHESE_EN_PAUSE else bande_finale()}
'''
    jsonld = {"@context": "https://schema.org", "@graph": [
        ORGA, CAMELIA,
        {"@type": "WebSite", "@id": f"{SITE}/#website", "name": "Papier Pivoine", "url": f"{SITE}/", "inLanguage": "fr",
         "publisher": {"@id": f"{SITE}/#organization"}},
        {"@type": "ItemList", "name": "Les carnets d’activités de Papier Pivoine", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "url": SITE + LIVRES[c]["url"], "name": LIVRES[c]["titre"].replace("'", "’")}
            for i, c in enumerate(livres)]}]}
    return page("rf-accueil", "Carnets et écriture douce pour hypersensibles · Papier Pivoine",
                "Des carnets d’activités et d’écriture douce pour les femmes hypersensibles et introverties. "
                "Ton cahier de dix activités à imprimer est offert.",
                "/", "/assets/rf/og-papier-pivoine.jpg", corps, en_tete, pied, jsonld=jsonld)


FAQ = [
    ("C'est vraiment gratuit ?", "Oui, entièrement. Je te demande seulement ton prénom et ton adresse e-mail, pour pouvoir t'envoyer ton cahier."),
    ("Il me faut une imprimante ?", "Une imprimante classique suffit, en couleur ou en noir et blanc. Tu peux imprimer tout le cahier, ou seulement les pages qui te tentent. Sans imprimante, une boutique de reprographie le fera pour quelques centimes."),
    ("Je n'ai jamais fait de livret, c'est compliqué ?", "Pas du tout. Je t'envoie un petit guide avec un dessin pour chaque geste. Et si tu préfères faire simple, imprime les pages à plat : ça marche très bien aussi."),
    ("Je vais recevoir beaucoup d'e-mails ?", "Non. Ma newsletter de temps en temps, avec une nouvelle activité à imprimer et un petit mot de moi. Jamais de spam, jamais de pression."),
    ("Je peux me désinscrire ?", "Bien sûr. Un lien t'attend en bas de chaque e-mail : un clic, et c'est fait."),
    ("Que deviennent mes données ?", "Ton prénom et ton e-mail servent uniquement à t'envoyer ma newsletter. Ils ne sont jamais vendus ni partagés."),
    ("Je peux l'offrir à une amie ?", "Oui : envoie-lui papierpivoine.fr/parenthese, elle recevra son propre cahier."),
]


def parenthese(en_tete, pied):
    resultats = [("jardin", "La parenthèse jardin", "tu te recharges dehors"),
                 ("cocon", "La parenthèse cocon", "ton refuge, c'est le dedans"),
                 ("reveuse", "La parenthèse rêveuse", "tu respires dans ton monde intérieur"),
                 ("compagnie", "La parenthèse douce compagnie", "tu te ressources à quelques-unes, dans un calme partagé")]
    corps = f'''
<section class="rf-sec rf-hero rf-creme" id="cadeau">
  <div class="rf-wrap rf-hero-grille">
    <div class="rf-hero-txt">
      <p class="rf-sur rf-sur-hero">Un cadeau pour toi · gratuit</p>
      <h1 class="rf-titre rf-titre-hero">Ma petite parenthèse</h1>
      <p class="rf-lead">Dix activités à imprimer pour souffler un peu, quand ta tête a besoin de calme. Écrire, colorier, jouer, un petit quiz : sans écran, sans score.</p>
      {coches()}
      {formulaire("rf-f1")}
    </div>
    <div class="rf-hero-img">{eventail()}</div>
  </div>
</section>

<section class="rf-sec rf-sable">
  <div class="rf-wrap">
    <div class="rf-tete">
      {surtitre("Pour qui")}
      <h2 class="rf-titre">Tu te reconnais ? <span class="rf-s">Moi aussi.</span></h2>
    </div>
    <ul class="rf-reco">
      <li><img src="{D.format('lune-feuillue')}" width="300" height="383" alt="" loading="lazy"><span>Autour de toi, ça se calme. Ta tête, pas encore.</span></li>
      <li><img src="{D.format('bougie')}" width="300" height="649" alt="" loading="lazy"><span>Tu as besoin de calme pour te recharger, et le téléphone ne te repose pas vraiment.</span></li>
      <li><img src="{D.format('tasse-fumante')}" width="300" height="520" alt="" loading="lazy"><span>Tu rêves d'un moment rien qu'à toi, où personne ne note rien.</span></li>
    </ul>
    <p class="rf-note rf-note-grande">C'est pour ces moments-là que j'ai fait ce petit cahier : pour moi d'abord, puis pour mes amies, et maintenant pour toi.</p>
  </div>
</section>

<section class="rf-sec rf-creme" id="pages">
  <div class="rf-wrap">
    <div class="rf-tete">
      {surtitre("Ce qui t'attend")}
      <h2 class="rf-titre">Dix parenthèses à <span class="rf-s">piocher</span></h2>
      <p class="rf-lead">Pas d'ordre, pas de bonne réponse. Pioche la page qui te fait envie, selon l'énergie du moment.</p>
    </div>
    <ul class="rf-pages rf-pages-grille">
{cartes_pages(True)}
    </ul>
    {COMPTES}
    <p class="rf-micro rf-centre">Illustrations du cahier : Julia Dreams, utilisées sous licence commerciale</p>
  </div>
</section>

<section class="rf-sec rf-sable">
  <div class="rf-wrap rf-duo">
    <div class="rf-duo-img rf-quiz-img"><img src="{P.format('04')}" width="520" height="739" alt="Page du cahier : Ta parenthèse à toi, les quatre résultats du quiz" loading="lazy"></div>
    <div class="rf-duo-txt">
      {surtitre("Le petit plus")}
      <h2 class="rf-titre">Quelle <span class="rf-s">parenthèse</span> es-tu ?</h2>
      <p class="rf-lead">Six questions tendres pour découvrir ce qui te recharge vraiment. Il n'y a que de jolis résultats.</p>
      <ul class="rf-resultats">
        {"".join(f'<li class="rf-res-{c}"><b>{t}</b><span>{d}</span></li>' for c, t, d in resultats)}
      </ul>
      <p><a class="rf-btn rf-btn-plein" href="#inscription">Je découvre la mienne <span aria-hidden="true">→</span></a></p>
    </div>
  </div>
</section>

<section class="rf-sec rf-creme">
  <div class="rf-wrap">
    <div class="rf-tete">
      {surtitre("Comment ça marche")}
      <h2 class="rf-titre">Trois gestes, et c'est sur ta <span class="rf-s">table</span></h2>
    </div>
    <ol class="rf-etapes">
      <li><span class="rf-num">1</span><img src="{D.format('coeur-aile')}" width="318" height="175" alt="" loading="lazy"><b>Tu t'inscris</b><span>Ton prénom, ton e-mail : dix secondes.</span></li>
      <li><span class="rf-num">2</span><img src="{D.format('noeud')}" width="320" height="146" alt="" loading="lazy"><b>Tu confirmes</b><span>Un clic dans l'e-mail que je t'envoie, et ton cahier arrive juste après.</span></li>
      <li><span class="rf-num">3</span><img src="{D.format('tasse-soucoupe')}" width="237" height="154" alt="" loading="lazy"><b>Tu imprimes, tu t'installes</b><span>À plat, ou plié en petit livret grâce au guide illustré.</span></li>
    </ol>
  </div>
</section>

<section class="rf-sec rf-sable">
  <div class="rf-wrap rf-duo rf-duo-inverse">
    <div class="rf-duo-txt">
      {surtitre("Qui t'écrit")}
      <h2 class="rf-titre">Bonjour, moi c'est <span class="rf-s">Camélia</span></h2>
      <p>Je ressens tout, moi aussi, et je me recharge au calme. Derrière Papier Pivoine, pas d'équipe : ma table, du papier, une tisane, et mon chat Bao, testeur en chef très sérieux.</p>
      <p>Je fabrique des cahiers d'activités tout doux, imprimés, pliés et agrafés à la main. Celui-ci, je te l'offre.</p>
      <p class="rf-signature">Camélia (et Bao)</p>
    </div>
    <div class="rf-duo-img"><img src="{D.format('theiere')}" width="700" height="724" alt="" loading="lazy"></div>
  </div>
</section>

<section class="rf-sec rf-creme">
  <div class="rf-wrap rf-etroit">
    <div class="rf-tete">
      {surtitre("Tes questions")}
      <h2 class="rf-titre">Avant de te <span class="rf-s">lancer</span></h2>
    </div>
    <div class="rf-faq">
      {"".join(f'<details><summary>{q}</summary><p>{r}</p></details>' for q, r in FAQ)}
    </div>
  </div>
</section>

{bande_finale()}
'''
    jsonld = {"@context": "https://schema.org", "@graph": [
        ORGA, CAMELIA,
        {"@type": "WebPage", "@id": f"{SITE}/parenthese/", "name": "Ma petite parenthèse", "url": f"{SITE}/parenthese/",
         "inLanguage": "fr", "isPartOf": {"@id": f"{SITE}/#website"}, "publisher": {"@id": f"{SITE}/#organization"}},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q.replace("'", "’"),
             "acceptedAnswer": {"@type": "Answer", "text": r.replace("'", "’")}} for q, r in FAQ]}]}
    return page("rf-parenthese", "Ma petite parenthèse · un cahier gratuit à imprimer · Papier Pivoine",
                "Dix activités douces à imprimer : écrire, colorier, jouer, un quiz pour te découvrir. "
                "Gratuit, sans écran, avec un guide pour faire un petit livret.",
                "/parenthese/", "/assets/rf/og-ma-petite-parenthese.jpg", corps, en_tete, pied, jsonld=jsonld)


def _adresse():
    adresse = "camelia@camelianguyen.fr"
    return "".join(f"&#{ord(c)};" for c in adresse)


def merci(en_tete, pied):
    corps = f'''
<section class="rf-sec rf-creme rf-court">
  <div class="rf-wrap rf-etroit rf-centre">
    <p class="rf-etape">Étape 2 sur 3</p>
    {surtitre("Presque fini")}
    <h1 class="rf-titre rf-titre-grand">Encore un <span class="rf-s">clic</span></h1>
    <p class="rf-lead">Je viens de t'envoyer un e-mail pour vérifier ton adresse. Ouvre-le, clique sur le lien, et ton cahier arrive juste après.</p>
    <p class="rf-boutons">
      <a class="rf-btn rf-btn-plein" href="https://mail.google.com/mail/u/0/#search/from%3Acamelia%40camelianguyen.fr" target="_blank" rel="noopener">Ouvrir Gmail</a>
      <a class="rf-btn rf-btn-trait" href="https://outlook.live.com/mail/0/" target="_blank" rel="noopener">Ouvrir Outlook</a>
      <a class="rf-btn rf-btn-trait" href="https://mail.yahoo.com/" target="_blank" rel="noopener">Ouvrir Yahoo</a>
    </p>
    <p class="rf-note">S'il n'est pas là, regarde dans les promotions ou les indésirables. Il vient de : <b>{_adresse()}</b></p>
  </div>
</section>
<section class="rf-sec rf-sable">
  <div class="rf-wrap rf-etroit">
    <div class="rf-tete">
      {surtitre("Petit conseil")}
      <h2 class="rf-titre">Pour que mes e-mails arrivent au bon <span class="rf-s">endroit</span></h2>
    </div>
    <ol class="rf-conseils">
      <li><b>Tu l'as trouvé dans les promotions ou les indésirables ?</b><span>Glisse-le dans ta boîte principale : mes prochains e-mails arriveront au bon endroit.</span></li>
      <li><b>Toujours rien après cinq minutes ?</b><span>Vérifie l'adresse que tu as tapée, ou <a href="/parenthese/#cadeau">réinscris-toi ici</a>. Et ajoute {_adresse()} à tes contacts.</span></li>
    </ol>
    <p class="rf-note rf-centre">En attendant, viens me dire bonjour sur Instagram : <a href="https://www.instagram.com/papierpivoine/" target="_blank" rel="noopener">@papierpivoine</a></p>
  </div>
</section>
'''
    return page("rf-merci", "Presque fini · Ma petite parenthèse · Papier Pivoine",
                "Encore un clic dans l’e-mail que je viens de t’envoyer, et ton cahier arrive.",
                "/parenthese/merci/", "/assets/rf/og-ma-petite-parenthese.jpg", corps, en_tete, pied, robots=True)


def _taille_pdf(nom):
    f = ICI / "fichiers" / nom
    mo = f.stat().st_size / 1_000_000 if f.exists() else 0
    return f"{mo:.1f}".replace(".", ",") + " Mo"


def telechargement(en_tete, pied):
    fichiers = [
        ("Ma-petite-parenthese_pages.pdf", "Le plus simple", "Le cahier, à plat", "PDF · 20 pages",
         "Imprime-le en A4 en choisissant « Ajuster à la page », ou feuillette-le sur ta tablette."),
        ("Ma-petite-parenthese_livret-A4.pdf", "", "Le livret à plier", "PDF · 5 feuilles A4 recto verso",
         "Pour un vrai petit cahier A5, plié et agrafé, comme mes cahiers faits main."),
        ("Ma-petite-parenthese_guide-impression.pdf", "", "Le guide d'impression", "PDF · 2 pages A4 illustrées",
         "Avec des dessins : les bons réglages, le pliage et l'agrafage."),
    ]
    cartes = "".join(f'''<li class="rf-fichier">
  {f'<span class="rf-chip rf-chip-decouvrir">{chip}</span>' if chip else '<span class="rf-chip rf-chip-vide"></span>'}
  <b>{titre}</b><span class="rf-fichier-m">{meta} · {_taille_pdf(nom)}</span><span>{texte}</span>
  <a class="rf-btn rf-btn-plein" href="/parenthese/fichiers/{nom}" download>Télécharger <span aria-hidden="true">↓</span></a>
</li>''' for nom, chip, titre, meta, texte in fichiers)
    atelier = (f'''<a class="rf-suite-carte" href="/atelier/"><img src="{D.format('petite-maison')}" width="360" height="162" alt="" loading="lazy">
      <b>L'Atelier</b><span>Mes petits cahiers faits à ma table, pliés et agrafés un par un.</span><span class="rf-lien">Découvrir</span></a>''' if ATELIER_EN_LIGNE else "")
    livres = "".join(f'<img src="{LIVRES[c]["img"]}" width="600" height="900" alt="" loading="lazy">' for c in ordre_livres())
    corps = f'''
<section class="rf-sec rf-creme rf-court">
  <div class="rf-wrap rf-etroit rf-centre">
    <p class="rf-etape">C'est confirmé</p>
    {surtitre("Bienvenue")}
    <h1 class="rf-titre rf-titre-grand">Ton <span class="rf-s">cahier</span> est là</h1>
    <p class="rf-lead">Te voilà. Voici ta petite parenthèse : trois fichiers à télécharger maintenant. Je te les ai aussi envoyés par e-mail, pour les retrouver quand tu veux.</p>
  </div>
  <div class="rf-wrap">
    <ul class="rf-fichiers">{cartes}</ul>
    <div class="rf-choix">
      <p><b>Envie de simplicité ?</b> Prends le cahier à plat et imprime seulement les pages qui te tentent.</p>
      <p><b>Tu aimes le joli papier ?</b> Prends le livret et le guide : en quinze minutes, tu as un vrai petit cahier.</p>
    </div>
  </div>
</section>
<section class="rf-sec rf-sable">
  <div class="rf-wrap rf-etroit">
    <div class="rf-tete">
      {surtitre("Et maintenant ?")}
      <h2 class="rf-titre">Ta première <span class="rf-s">parenthèse</span></h2>
    </div>
    <ol class="rf-conseils">
      <li><b>Commence par le quiz</b><span>Page 3 : six questions pour découvrir quelle parenthèse tu es.</span></li>
      <li><b>Partage ton résultat</b><span>Jardin, cocon, rêveuse ou douce compagnie ? Dis-le-moi en story avec <a href="https://www.instagram.com/papierpivoine/" target="_blank" rel="noopener">@papierpivoine</a> : ça me fait toujours sourire.</span></li>
      <li><b>Guette ta boîte mail</b><span>La suite arrive dans ta boîte mail : une nouvelle activité à imprimer et un petit mot de moi.</span></li>
    </ol>
    <div class="rf-partage">
      <p><b>Une amie qui ressent tout, elle aussi ?</b> Envoie-lui ce lien : elle recevra son propre cahier.</p>
      <p class="rf-partage-lien"><span>papierpivoine.fr/parenthese</span>
        <button type="button" class="rf-btn rf-btn-trait" data-copier="https://papierpivoine.fr/parenthese/">Copier le lien</button>
        <a class="rf-btn rf-btn-trait" href="https://wa.me/?text=Un%20petit%20cahier%20gratuit%20%C3%A0%20imprimer%20pour%20souffler%20un%20peu%20%3A%20https%3A%2F%2Fpapierpivoine.fr%2Fparenthese%2F" target="_blank" rel="noopener">WhatsApp</a>
        <a class="rf-btn rf-btn-trait" href="mailto:?subject=Ma%20petite%20parenth%C3%A8se&amp;body=Un%20petit%20cahier%20gratuit%20%C3%A0%20imprimer%20%3A%20https%3A%2F%2Fpapierpivoine.fr%2Fparenthese%2F">E-mail</a>
      </p>
    </div>
  </div>
</section>
<section class="rf-sec rf-creme">
  <div class="rf-wrap">
    <div class="rf-suite">
      <a class="rf-suite-carte rf-suite-livres" href="/activites/"><span class="rf-suite-couv">{livres}</span>
      <b>La Bibliothèque</b><span>Mes livres d'activités, 138 à 160 pages, sur Amazon.</span><span class="rf-lien">Découvrir</span></a>
      {atelier}
    </div>
  </div>
</section>
'''
    return page("rf-telechargement", "Ton cahier est là · Ma petite parenthèse · Papier Pivoine",
                "Tes trois fichiers à télécharger : le cahier à plat, le livret à plier et le guide d’impression.",
                "/parenthese/telechargement/", "/assets/rf/og-ma-petite-parenthese.jpg", corps, en_tete, pied, robots=True,
                script=SCRIPT_COPIER)


# ── La trêve des confiseuses (18 déc. 2026) : /treve/, /treve/merci/, /treve/telechargement/ ──────────────
# Les textes viennent de son livret, mot pour mot (couverture, p. 2 « Bienvenue », p. 3 « La semaine en un coup
# d'œil ») ; les quelques lignes neuves (la ligne newsletter, Instagram, le partage) attendent son oui.
TREVE_JOURS = [  # p. 3, avec les badges de durée du livret
    ("25", "Savourer", "Le Bingo de Noël en douce", "Jeu de poche", "5 min"),
    ("26", "Se reposer", "Le coloriage magique de la journée pyjama", "Coloriage", "10 min"),
    ("27", "Se connaître", "Quel dessert de Noël es-tu ?", "Quiz", "5 min"),
    ("28", "Jouer", "Mots mêlés à message secret", "Mots mêlés", "10 min"),
    ("29", "Créer", "Le jeu des styles", "Jeu d'écriture", "10 min"),
    ("30", "Célébrer", "L'Abécédaire de mon année", "Alphabet", "10 min"),
    ("31", "Souhaiter", "Ma carte de vœux à moi-même", "Carte à poster", "10 min"),
]
TREVE_IL_FAUT = [  # p. 2, « Ce qu'il te faut »
    "un crayon ou un stylo",
    "4 crayons de couleur pour le 26 : rouge pivoine, rose poudré, crème et vert sapin",
    "des ciseaux, pour le 25 et le 31",
    "un trombone (ou un dé), pour le 29",
    "un minuteur, pour le 30 (ton téléphone fera l'affaire)",
    "une enveloppe et un timbre, pour le 31",
]
TREVE_IMPRIMER = [  # p. 2, « Pour imprimer » (« cette page » y désigne la page « Bienvenue »)
    # Camélia, 19 déc. 2026 : les deux lignes « À l'écran… » et « Ton imprimante… », telles qu'elle les a écrites.
    "À l'écran, les pages ont l'air mélangées, et c'est normal : elles se remettent dans l'ordre quand tu plies les feuilles.",
    "Recto verso, retournement sur le bord court, taille réelle (100 %).",
    "Ton imprimante ne fait pas le recto verso toute seule ? Imprime une feuille à la fois : la page 1, puis la page 2 au dos, et ainsi de suite jusqu'à la page 12.",
    "Plie chaque feuille en deux, emboîte-les dans l'ordre, puis agrafe ou couds au milieu.",
    "Fais un essai avec la feuille 1 : au dos de la couverture, tu dois trouver la page « Bienvenue », à l'endroit.",
    "Les cartes à découper ont un verso blanc : coupe sans crainte. Les tirets ✂ se découpent, les petits points se plient.",
]
# Camélia : « Mention clearly that by signing up to download this free program, they'll be added automatically
# to my free monthly newsletter ». Sous chaque bouton, en taille lisible (pas en petits caractères).
TREVE_NOTE = ("<b>Bon à savoir :</b> en t'inscrivant pour télécharger ce programme offert, tu seras automatiquement "
              "inscrite à ma newsletter gratuite, qui arrive le premier dimanche du mois. "
              "Tu te désinscris en un clic, quand tu veux.")
TREVE_OG = "/assets/rf/og-la-treve-des-confiseuses.jpg"
TREVE_INSTA = ("Du 25 au 31 décembre, je fais la trêve avec toi sur Instagram : "
               '<a href="https://www.instagram.com/papierpivoine/" target="_blank" rel="noopener">@papierpivoine</a>')


def _treve_formulaire(ident):
    return formulaire(ident, "Je reçois mon livret", KIT_TREVE, TREVE_NOTE, "rf-form-treve")


def _taille_treve():
    f = TREVE / TREVE_PDF
    mo = f.stat().st_size / 1_000_000 if f.exists() else 0
    return f"{mo:.1f}".replace(".", ",") + " Mo"


def treve_en_cours():
    return datetime.date.today() <= TREVE_LIENS_JUSQUA


TREVE_FINIE_TITRE = "La trêve est finie · Papier Pivoine"


def treve_finie():
    """Ce que /treve/ montre à partir du 1er janvier 2027 : Ma petite parenthèse à la place (Camélia, 23 déc. 2026)."""
    suite = ("Mais si tu as envie d'un petit moment rien qu'à toi, je t'offre Ma petite parenthèse : "
             "dix activités à imprimer pour souffler un peu, quand ta tête a besoin de calme.")
    points, form, image = coches(), formulaire("rf-t3"), eventail()
    return f'''
<section class="rf-sec rf-hero rf-creme">
  <div class="rf-wrap rf-hero-grille">
    <div class="rf-hero-txt">
      <p class="rf-sur rf-sur-hero">La trêve des confiseuses</p>
      <h1 class="rf-titre rf-titre-hero">La trêve est <span class="rf-s">finie</span></h1>
      <p class="rf-lead">C'était du 25 au 31 décembre, et les inscriptions sont fermées. {suite}</p>
      {points}
      {form}
    </div>
    <div class="rf-hero-img">{image}</div>
  </div>
  <div class="rf-wrap">
    <p class="rf-note rf-note-grande">Tu t'étais déjà inscrite à la trêve ? Ton livret est toujours à toi : le bouton de mon e-mail t'y ramène quand tu veux.</p>
  </div>
</section>
'''


# Minuit, heure de Paris : au chargement, au retour sur un onglet resté ouvert, et au moment d'envoyer le formulaire.
TREVE_SCRIPT = f"""<script>
(function () {{
  var fin = Date.parse("{TREVE_FERME_A}"), avant = document.getElementById("treve-ouverte"), apres = document.getElementById("treve-finie");
  function fermer() {{
    if (Date.now() < fin) return false;
    if (apres.hidden) {{ avant.hidden = true; apres.hidden = false; document.title = "{TREVE_FINIE_TITRE}"; window.scrollTo(0, 0); }}
    return true;
  }}
  fermer();
  document.addEventListener("visibilitychange", fermer);
  avant.addEventListener("submit", function (ev) {{ if (fermer()) {{ ev.preventDefault(); ev.stopPropagation(); }} }}, true);
}})();
</script>"""


def treve(en_tete, pied):
    if not treve_en_cours():
        return page("rf-treve", TREVE_FINIE_TITRE,
                    "La trêve des confiseuses, c’était du 25 au 31 décembre. Un autre petit cadeau t’attend sur cette page.",
                    "/treve/", "/assets/rf/og-papier-pivoine.jpg", treve_finie(), en_tete, pied, robots=True)
    coches_treve = ["7 jours, 7 petits cadeaux, du 25 au 31 décembre",
                    "Chaque jour, un verbe et un petit jeu : 5 ou 10 minutes",
                    "Un livret A5 de 24 pages à imprimer chez toi, solutions incluses"]
    jours = "\n".join(f'''<li class="rf-jour">
  <span class="rf-jour-quand"><span class="rf-jour-date">{n}{NBSP}déc.</span><span class="rf-jour-verbe">{verbe}</span></span>
  <span class="rf-jour-quoi"><span class="rf-jour-t">{titre}</span><span class="rf-jour-type">{genre}</span></span>
  <span class="rf-jour-min">{duree}</span>
</li>''' for n, verbe, titre, genre, duree in TREVE_JOURS)
    corps = f'''<div id="treve-ouverte">
<section class="rf-sec rf-hero rf-creme" id="cadeau">
  <div class="rf-wrap rf-hero-grille">
    <div class="rf-hero-txt">
      <p class="rf-sur rf-sur-hero">Offert · du 25 au 31 décembre</p>
      <h1 class="rf-titre rf-titre-hero">La trêve des confiseuses</h1>
      <p class="rf-lead">Que tu passes les fêtes en solo ou bien entourée, offre-toi chaque jour 5{NBSP}à{NBSP}10{NBSP}minutes rien qu'à toi : pour t'amuser… et te faire du bien au passage.</p>
      <ul class="rf-coches">{"".join(f"<li>{COCHE}<span>{c}</span></li>" for c in coches_treve)}</ul>
      {_treve_formulaire("rf-t1")}
    </div>
    <div class="rf-hero-img">
      <div class="rf-eventail" aria-hidden="true">
        <img class="rf-e3" src="{T.format('p08')}" width="520" height="736" alt="">
        <img class="rf-e2" src="{T.format('p03')}" width="520" height="736" alt="">
        <img class="rf-e1" src="{T.format('couverture')}" width="720" height="1018" alt="">
        <span class="rf-badge"><span class="rf-badge-s">offert</span><span class="rf-badge-c">7 jours</span></span>
      </div>
    </div>
  </div>
</section>

<section class="rf-sec rf-sable">
  <div class="rf-wrap">
    <div class="rf-tete">
      {surtitre("Ton programme")}
      <h2 class="rf-titre">La semaine en un coup <span class="rf-s">d'œil</span></h2>
      <p class="rf-lead">Ici, pas de devoirs, pas de bonne réponse, pas de résolutions. Juste toi, un crayon et dix petites minutes (et plus si affinités).</p>
    </div>
    <ol class="rf-jours">
{jours}
    </ol>
    <p class="rf-note rf-note-grande">{TREVE_INSTA}</p>
  </div>
</section>

<section class="rf-sec rf-creme" id="inscription">
  <div class="rf-wrap">
    <div class="rf-bande">
      <div class="rf-bande-txt">
        {surtitre("La trêve des confiseuses", False)}
        <h2 class="rf-titre">Ta <span class="rf-s">trêve</span> t'attend.</h2>
        <p class="rf-lead">Sept petits cadeaux à ouvrir un par un, en solo ou bien entourée : pour t'amuser, et te faire du bien au passage.</p>
        {_treve_formulaire("rf-t2")}
      </div>
      <div class="rf-bande-img" aria-hidden="true">
        <img src="{T.format('couverture')}" width="720" height="1018" alt="" loading="lazy">
        <img class="rf-bande-brin" src="{D.format('branche')}" width="500" height="761" alt="" loading="lazy">
      </div>
    </div>
  </div>
</section>
</div>
<div id="treve-finie" hidden>{treve_finie()}</div>
{TREVE_SCRIPT}
'''
    return page("rf-treve", "La trêve des confiseuses · un livret offert, du 25 au 31 décembre · Papier Pivoine",
                "Sept petits cadeaux à ouvrir un par un, du 25 au 31 décembre : 5 à 10 minutes par jour rien qu’à toi, "
                "pour t’amuser et te faire du bien au passage. Un livret A5 offert, à imprimer chez toi.",
                "/treve/", TREVE_OG, corps, en_tete, pied, robots=True)


def treve_merci(en_tete, pied):
    corps = f'''
<section class="rf-sec rf-creme rf-court">
  <div class="rf-wrap rf-etroit rf-centre">
    <p class="rf-etape">Étape 2 sur 3</p>
    {surtitre("Presque fini")}
    <h1 class="rf-titre rf-titre-grand">Encore un <span class="rf-s">clic</span></h1>
    <p class="rf-lead">Je viens de t'envoyer un e-mail pour vérifier ton adresse. Ouvre-le, clique sur le bouton, et ton livret arrive juste après.</p>
    <p class="rf-boutons">
      <a class="rf-btn rf-btn-plein" href="https://mail.google.com/mail/u/0/#search/from%3Acamelia%40camelianguyen.fr" target="_blank" rel="noopener">Ouvrir Gmail</a>
      <a class="rf-btn rf-btn-trait" href="https://outlook.live.com/mail/0/" target="_blank" rel="noopener">Ouvrir Outlook</a>
      <a class="rf-btn rf-btn-trait" href="https://mail.yahoo.com/" target="_blank" rel="noopener">Ouvrir Yahoo</a>
    </p>
    <p class="rf-note">Son titre : « Un dernier clic, et ta trêve des confiseuses est à toi ». S'il n'est pas là, regarde dans les promotions ou les indésirables. Il vient de : <b>{_adresse()}</b></p>
  </div>
</section>
<section class="rf-sec rf-sable">
  <div class="rf-wrap rf-etroit">
    <div class="rf-tete">
      {surtitre("Petit conseil")}
      <h2 class="rf-titre">Pour que mes e-mails arrivent au bon <span class="rf-s">endroit</span></h2>
    </div>
    <ol class="rf-conseils">
      <li><b>Tu l'as trouvé dans les promotions ou les indésirables ?</b><span>Glisse-le dans ta boîte principale : mes prochains e-mails arriveront au bon endroit.</span></li>
      <li><b>Toujours rien après cinq minutes ?</b><span>Vérifie l'adresse que tu as tapée, ou <a href="/treve/#cadeau">réinscris-toi ici</a>. Et ajoute {_adresse()} à tes contacts.</span></li>
    </ol>
    <p class="rf-note">{TREVE_INSTA}</p>
  </div>
</section>
'''
    return page("rf-merci", "Presque fini · La trêve des confiseuses · Papier Pivoine",
                "Encore un clic dans l’e-mail que je viens de t’envoyer, et ton livret arrive.",
                "/treve/merci/", TREVE_OG, corps, en_tete, pied, robots=True)


def treve_telechargement(en_tete, pied):
    lien = f"{SITE}/treve/"
    message = f"La trêve des confiseuses, un petit livret gratuit à imprimer, du 25 au 31 décembre : {lien}"
    wa = "https://wa.me/?text=" + quote(message, safe="")
    mail = "mailto:?subject=" + quote("La trêve des confiseuses", safe="") + "&amp;body=" + quote(message, safe="")
    liste = lambda items: "".join(f"<li>{COCHE}<span>{i}</span></li>" for i in items)
    livres = "".join(f'<img src="{LIVRES[c]["img"]}" width="600" height="900" alt="" loading="lazy">' for c in ordre_livres())
    if treve_en_cours():
        accueil_txt = "Te voilà. Voici ton livret, à télécharger et à imprimer chez toi."
        description = "Ton livret à télécharger et à imprimer chez toi."
        rendez_vous, insta = 'Commence quand tu <span class="rf-s">veux</span>', TREVE_INSTA
        # vrai quel que soit le jour où elle s'inscrit, avant ou pendant la semaine
        premier = ('<li><b>Ton premier cadeau est page 4</b><span>C\'est celui du 25. Si tu arrives en cours de route, '
                   'commence par celui du jour ou par le premier, comme tu préfères.</span></li>\n      ')
        partage = f'''
    <div class="rf-partage">
      <p><b>Une amie qui aurait bien besoin d'une trêve, elle aussi ?</b> Envoie-lui ce lien : elle recevra son propre livret.</p>
      <p class="rf-partage-lien"><span>papierpivoine.fr/treve</span>
        <button type="button" class="rf-btn rf-btn-trait" data-copier="{lien}">Copier le lien</button>
        <a class="rf-btn rf-btn-trait" href="{wa}" target="_blank" rel="noopener">WhatsApp</a>
        <a class="rf-btn rf-btn-trait" href="{mail}">E-mail</a>
      </p>
    </div>'''
    else:  # à partir du 1er janvier : le livret reste, sans la date ni le partage (/treve/ ne le donne plus)
        accueil_txt = "Te voilà. Voici ton livret, à télécharger et à imprimer quand tu veux."
        description = "Ton livret à télécharger et à imprimer chez toi."
        rendez_vous = 'On se retrouve <span class="rf-s">bientôt</span>'
        insta = ("Des activités douces et cosy, avec beaucoup d'écriture : "
                 '<a href="https://www.instagram.com/papierpivoine/" target="_blank" rel="noopener">@papierpivoine</a>')
        partage = premier = ""
    corps = f'''
<section class="rf-sec rf-creme rf-court">
  <div class="rf-wrap rf-etroit rf-centre">
    <p class="rf-etape">C'est confirmé</p>
    {surtitre("Bienvenue")}
    <h1 class="rf-titre rf-titre-grand">Ta <span class="rf-s">trêve</span> est là</h1>
    <p class="rf-lead">{accueil_txt}</p>
  </div>
  <div class="rf-wrap">
    <ul class="rf-fichiers rf-fichiers-un"><li class="rf-fichier">
  <span class="rf-chip rf-chip-vide"></span>
  <b>Ton livret à plier</b><span class="rf-fichier-m">PDF · 6 feuilles A4 recto verso · {_taille_treve()}</span><span>Pour un vrai petit livret A5 de 24 pages, plié et agrafé (ou cousu).</span>
  <a class="rf-btn rf-btn-plein" href="/treve/fichiers/{TREVE_PDF}" download>Télécharger <span aria-hidden="true">↓</span></a>
</li></ul>
    <p class="rf-note">Garde cette page dans tes favoris : ton livret t'y attend.</p>
    <div class="rf-deux">
      <div class="rf-deux-carte"><h2 class="rf-deux-t">Pour imprimer</h2><ul>{liste(TREVE_IMPRIMER)}</ul></div>
      <div class="rf-deux-carte"><h2 class="rf-deux-t">Ce qu'il te faut</h2><ul>{liste(TREVE_IL_FAUT)}</ul></div>
    </div>
  </div>
</section>
<section class="rf-sec rf-sable">
  <div class="rf-wrap rf-etroit">
    <div class="rf-tete">
      {surtitre("Et maintenant ?")}
      <h2 class="rf-titre">{rendez_vous}</h2>
    </div>
    <ol class="rf-conseils">
      {premier}<li><b>Retrouve-moi sur Instagram</b><span>{insta}</span></li>
      <li><b>Guette ta boîte mail</b><span>Ma newsletter arrive le premier dimanche du mois : un thème de saison, un exercice d'écriture douce et mes nouvelles.</span></li>
    </ol>{partage}
  </div>
</section>
<section class="rf-sec rf-creme">
  <div class="rf-wrap">
    <div class="rf-suite">
      <a class="rf-suite-carte rf-suite-livres" href="/activites/"><span class="rf-suite-couv">{livres}</span>
      <b>La Bibliothèque</b><span>Mes livres d'activités, 138 à 160 pages, sur Amazon.</span><span class="rf-lien">Découvrir</span></a>
    </div>
  </div>
</section>
'''
    return page("rf-telechargement", "Ta trêve est là · La trêve des confiseuses · Papier Pivoine",
                description,
                "/treve/telechargement/", TREVE_OG, corps, en_tete, pied, robots=True, script=SCRIPT_COPIER)


# ── La semaine offerte (24 déc. 2026) : /semaine-offerte/telechargement/ ─────────────────────────────────
# Camélia, 24 déc. 2026 : « Instead of putting the free week and the paid version of Mental Léger in Google Drive, how
# about put them on papierpivoine.fr as for others? ». Le premier e-mail de bienvenue, la page /sondage/ et le clic de
# confirmation de chaque formulaire qui donne la semaine mènent ici. Page cachée comme celles des deux autres cadeaux.
# Le 25 déc. 2026, elle demande que chaque inscrite reçoive aussi deux versions à imprimer et à relier chez soi, une en A4
# et un livret A5. Les quatre PDF : mental-leger/version-7/semaine-offerte/ des documents du projet, sans police dedans.
# Le livret dit que les deux autres versions sont « là où tu as téléchargé ce livret » : elles restent donc ensemble ici,
# avec le guide. Depuis le 26 déc. 2026, il est fait comme le premier livret du programme : 40 pages sur dix feuilles,
# chaque jour sur deux pages, et ses propres numéros de page (« Pourquoi je commence ce programme » p. 12, le jour 1
# p. 18). Le fichier à remplir et l'édition A4 gardent les mêmes numéros (p. 7, p. 10).
# Les images : les vraies pages, à la même échelle (mental-leger/source/page-semaine-offerte/images_semaine.py).
# Le programme payant ne vient JAMAIS ici : ce dépôt est public.
# Les conseils viennent des pages 2, 3, 7 et 10 des PDF et du guide. Pas un mot du programme complet : les pages
# d'inscription promettent « Je t'en parlerai à la fin de ta semaine, pas avant. ».
SEMAINE_IMPRIMER = [  # « L'imprimer et le relier » (p. 3 de l'édition A4) et « L'imprimer, le plier, le relier » (le guide)
    "Choisis la taille réelle (100 %), et pas « Ajuster à la page », qui rétrécit tout.",
    "Imprime en recto verso. L'édition A4 se retourne sur le bord long, et le livret sur le bord court.",
    "Fais d'abord un essai avec les pages 3 et 4 du fichier, pour vérifier le sens du recto verso sur ton imprimante.",
    "Si tu veux juste les pages où tu écris, imprime de la page 7 à la page 16 de l'édition A4.",
    "Pour la reliure, regarde la page 3 de l'édition A4 ou le guide du livret.",
]
SEMAINE_ECRAN = [  # p. 3 du fichier à remplir : « Sur tablette, au stylet », « Au clavier », « Bon à savoir, si tu tapes »
    "Sur tablette, au stylet : ouvre le fichier à remplir dans GoodNotes, Notability ou ton appli de notes.",
    "Au clavier : ouvre-le avec Adobe Acrobat Reader (gratuit, sur ordinateur, tablette et téléphone), Aperçu sur Mac, Chrome ou Edge.",
    "Clique sur une ligne et écris. Les cases, ta météo et les pivoines se cochent d'un clic.",
    "Pense à enregistrer, et garde une copie de ton fichier rempli.",
]


def _taille_semaine(nom=SEMAINE_PDF):
    f = SEMAINE / nom
    mo = f.stat().st_size / 1_000_000 if f.exists() else 0
    return f"{mo:.1f}".replace(".", ",") + " Mo"


def _semaine_versions():
    """Les trois versions de la semaine, dans l'ordre : l'image (largeur réelle en millimètres, ombre comprise, pour
    que les trois restent à la même échelle), le titre, les détails, une ou deux phrases, puis les boutons."""
    def bouton(nom, mot, lu, style="rf-btn-plein"):  # « lu » : ce qu'un lecteur d'écran dit en plus du mot affiché
        return (f'<a class="rf-btn {style}" href="/semaine-offerte/fichiers/{nom}" download>'
                f'<span>{mot}<span class="rf-lbl">{lu}</span></span> <span aria-hidden="true">↓</span></a>')

    versions = [
        ("a-l-ecran", 478, 612, "Le fichier à remplir", f"PDF à remplir · 23 pages A4 · {_taille_semaine(SEMAINE_PDF)}",
         "Tu écris dedans à l'écran, sur tablette avec un stylet ou sur ordinateur au clavier.",
         bouton(SEMAINE_PDF, "Télécharger", " le fichier à remplir")),
        ("edition-a4", 468, 642, "L'édition A4, à relier", f"PDF à imprimer · 12 feuilles A4 · {_taille_semaine(SEMAINE_A4)}",
         "Tu l'imprimes chez toi en grand, avec toute la place pour écrire. La marge de gauche est large, pour l'agrafer ou la ranger dans un classeur.",
         bouton(SEMAINE_A4, "Télécharger", " l'édition A4, à relier")),
        ("livret-a5", 642, 468, "Le livret A5", f"PDF à imprimer · 10 feuilles A4 · {_taille_semaine(SEMAINE_LIVRET)}",
         "C'est un petit cahier de 40 pages à glisser dans ton sac, et chaque journée tient sur une double page. Tu plies les dix feuilles en deux et tu les agrafes au milieu, et le guide te montre comment faire.",
         bouton(SEMAINE_LIVRET, "Le livret", " A5, télécharger")
         + bouton(SEMAINE_GUIDE, "Le guide", " du livret, deux pages A4, télécharger", "rf-btn-trait")),
    ]
    return "".join(f'''<li class="rf-fichier">
  <span class="rf-fichier-img"><img src="/assets/rf/semaine/semaine-offerte-{img}.webp" width="{l}" height="{h}" style="width:{l / 2 * .66:.0f}px" alt=""></span>
  <div class="rf-fichier-txt"><b>{titre}</b><span class="rf-fichier-m">{meta}</span><p>{texte}</p>
  <div class="rf-fichier-b">{boutons}</div></div>
</li>''' for img, l, h, titre, meta, texte, boutons in versions)


def semaine_telechargement(en_tete, pied):
    lien = f"{SITE}/semaine-offerte/"
    message = f"Une semaine d'écriture douce offerte, à imprimer ou à remplir à l'écran : {lien}"
    wa = "https://wa.me/?text=" + quote(message, safe="")
    mail = "mailto:?subject=" + quote("Une semaine d'écriture douce, offerte", safe="") + "&amp;body=" + quote(message, safe="")
    liste = lambda items: "".join(f"<li>{COCHE}<span>{i}</span></li>" for i in items)
    livres = "".join(f'<img src="{LIVRES[c]["img"]}" width="600" height="900" alt="" loading="lazy">' for c in ordre_livres())
    corps = f'''
<section class="rf-sec rf-creme rf-court">
  <div class="rf-wrap rf-etroit rf-centre">
    <p class="rf-etape">C'est confirmé</p>
    {surtitre("Bienvenue")}
    <h1 class="rf-titre rf-titre-grand">Ta première <span class="rf-s">semaine</span> est là</h1>
    <p class="rf-lead">Te voilà. Voici ta première semaine d'écriture douce, en trois versions. Ce sont les mêmes exercices, alors prends celle qui te va, ou les trois si tu hésites.</p>
  </div>
  <div class="rf-wrap">
    <ul class="rf-fichiers rf-fichiers-images">{_semaine_versions()}</ul>
    <p class="rf-note">Je t'envoie aussi le lien par e-mail, et tu peux garder cette page dans tes favoris.</p>
    <div class="rf-deux">
      <div class="rf-deux-carte"><h2 class="rf-deux-t">Pour imprimer</h2><ul>{liste(SEMAINE_IMPRIMER)}</ul></div>
      <div class="rf-deux-carte"><h2 class="rf-deux-t">Pour écrire à l'écran</h2><ul>{liste(SEMAINE_ECRAN)}</ul></div>
    </div>
  </div>
</section>
<section class="rf-sec rf-sable">
  <div class="rf-wrap rf-etroit">
    <div class="rf-tete">
      {surtitre("Et maintenant ?")}
      <h2 class="rf-titre">Commence quand tu <span class="rf-s">veux</span></h2>
    </div>
    <ol class="rf-conseils">
      <li><b>Ouvre ta semaine page 7</b><span>C'est « Pourquoi je commence ce programme », et dans le livret, c'est la page 12. Il y a dix petites cases, et tu coches ce qui te parle.</span></li>
      <li><b>Le jour 1 est page 10</b><span>Dans le livret, c'est la page 18. Tu peux le faire un lundi ou n'importe quel jour, et si tu n'as que cinq minutes, ça suffit.</span></li>
      <li><b>Guette ta boîte mail</b><span>Ma newsletter arrive le premier dimanche du mois : un thème de saison, un exercice d'écriture douce et mes nouvelles.</span></li>
    </ol>
    <div class="rf-partage">
      <p><b>Une amie qui ressent tout, elle aussi ?</b> Envoie-lui ce lien : elle recevra sa propre semaine.</p>
      <p class="rf-partage-lien"><span>papierpivoine.fr/semaine-offerte</span>
        <button type="button" class="rf-btn rf-btn-trait" data-copier="{lien}">Copier le lien</button>
        <a class="rf-btn rf-btn-trait" href="{wa}" target="_blank" rel="noopener">WhatsApp</a>
        <a class="rf-btn rf-btn-trait" href="{mail}">E-mail</a>
      </p>
    </div>
  </div>
</section>
<section class="rf-sec rf-creme">
  <div class="rf-wrap">
    <div class="rf-suite">
      <a class="rf-suite-carte rf-suite-livres" href="/activites/"><span class="rf-suite-couv">{livres}</span>
      <b>La Bibliothèque</b><span>Mes livres d'activités, 138 à 160 pages, sur Amazon.</span><span class="rf-lien">Découvrir</span></a>
    </div>
  </div>
</section>
'''
    return page("rf-telechargement", "Ta première semaine est là · Mental Léger · Papier Pivoine",
                "Ta première semaine d'écriture douce, à remplir à l'écran ou à imprimer et à relier chez toi.",
                SEMAINE_ADRESSE, "/assets/rf/og-papier-pivoine.jpg", corps, en_tete, pied, robots=True, script=SCRIPT_COPIER)


# ── La question de l'e-mail de bienvenue (24 déc. 2026) : /sondage/ ───────────────────────────────────────
# Camélia, 24 déc. 2026 : « You removed the links from the welcome email poll? please put them back ». Les sept
# réponses du premier e-mail de bienvenue mènent ici (/sondage/?bienvenue=1 à 7) : la page note la réponse et dit
# merci. Sans numéro de réponse dans l'adresse, elle montre la question. Le même jour, 08:50 : « I need to know who
# answer what ». Chaque lien porte donc aussi « &abo={{ subscriber.id }} », le numéro de la lectrice chez Kit, que Kit
# remplit à l'envoi et qui ne dit rien à personne d'autre : jamais son adresse e-mail ni son prénom dans un lien. Page cachée : noindex, hors du menu, du pied de page
# et du sitemap, et la pop-up « La lettre » ne s'y ouvre pas (celles qui viennent de l'e-mail sont déjà inscrites).
# À ne jamais supprimer : les e-mails déjà envoyés mènent à cette adresse.
# Les remerciements sont les siens (claude/PAGES_MERCI_SONDAGE.md), avec « newsletters » au lieu de « lettres »
# (sa règle du 1er novembre). Les réponses arrivent dans son Google Sheet « Papier Pivoine Polls », onglet « Votes ».
SONDAGE_URL = "https://script.google.com/macros/s/AKfycbzAmDtdW6o5sdQzOotYXnmPmRFUvkbasmoGInjqHFikdjV-MabfCS1Pj4QsS2tVMq3-gg/exec"
SONDAGE_REPONSES = [  # les réponses de l'e-mail, dans l'ordre, et ce que chacune ajoute sous le merci
    ("Ma tête ne s'arrête jamais vraiment", "Pour ta semaine offerte",
     'Ta semaine offerte est faite pour ça. Commence par le jour 1, <span class="nw">« Le vidage »,</span> page 10.'),
    ("Je rejoue les conversations le soir", "Pour ta semaine offerte",
     "Le jour 3 de ta semaine offerte, page 12, te pose la question « est-ce que je peux agir dessus ? ». "
     "Et dans le programme complet, la semaine 2 est faite pour ces pensées-là."),
    ("Je rentre vidée, sans toujours savoir pourquoi", "Pour ta semaine offerte",
     'Le jour 4 de ta semaine offerte, page 13, te fait revenir par les sens avec le <span class="nw">5-4-3-2-1</span>. '
     "Et dans le programme complet, la semaine 3 t'aide à protéger ton énergie."),
    ("Je me parle plus durement qu'à une amie", "Pour la suite",
     "Dans le programme complet, toute la semaine 4 est là pour ça, te parler comme à une amie. "
     "En attendant, tu peux commencer par le jour 1, page 10."),
    ("Je dis oui alors que je voudrais dire non", "Pour la suite",
     "Dans le programme complet, la semaine 5 t'aide à trouver tes mots pour dire non. "
     "En attendant, tu peux commencer par le jour 1, page 10."),
    ("Je me sens seule, même entourée", None, None),   # son merci à elle, sans bouton ni programme
    ("Autre chose (je te raconte)", None, None),       # la page où elle écrit
]

# Ce que la page envoie : le numéro de la réponse, le message si elle en écrit un, et qui répond, dans la colonne
# « vote id » : « kit- » suivi de son numéro chez Kit (sa fiche : app.kit.com/subscribers/<numéro>), ou un numéro tiré au
# hasard quand le lien n'en porte pas (la page ouverte autrement que depuis l'e-mail). Son navigateur le garde, pour que
# rouvrir la page ne compte pas deux fois et que changer de réponse remplace la première, puis la page l'enlève de la
# barre d'adresse. Un deuxième message a sa propre ligne (« kit-<numéro>-2 »). Le merci s'affiche sans attendre Google.
SONDAGE_SCRIPT = """<script>
(function () {
  var zone = document.getElementById("sondage"), oups = document.getElementById("sondage-oups");
  var form = zone.querySelector("form"), mot = form.querySelector("textarea"), rate = form.querySelector(".rf-err"), bouton = form.querySelector("button");
  var cle = "pp-sondage-bienvenue", garde = {}, choix = 0;
  try { garde = JSON.parse(localStorage.getItem(cle)) || {}; } catch (e) {}
  function garder() { try { localStorage.setItem(cle, JSON.stringify(garde)); return true; } catch (e) { return false; } }
  function hasard() {
    return Array.prototype.map.call(crypto.getRandomValues(new Uint8Array(16)), function (o) { return ("0" + o.toString(16)).slice(-2); }).join("");
  }
  function montrer(ecran, auClic) {
    zone.querySelectorAll("[data-ecran]").forEach(function (e) {
      e.hidden = e.getAttribute("data-ecran") !== ecran;
      if (e.hidden) return;
      document.title = e.getAttribute("data-titre");
      if (auClic) { window.scrollTo(0, 0); e.querySelector("h1").focus({ preventScroll: true }); }
    });
  }
  function envoyer(texte) {
    if (!garde.id) garde.id = hasard();
    var corps = { poll: "bienvenue", choice: choix, vid: garde.id };
    if (texte) corps.text = texte;
    return fetch("%s", { method: "POST", headers: { "Content-Type": "text/plain;charset=utf-8" }, body: JSON.stringify(corps), keepalive: true, credentials: "omit" })
      .then(function (r) { return r.json(); })
      .then(function (d) { if (!d.ok) throw new Error(d.error); garde.choix = corps.choice; garder(); });
  }
  function noter() {
    oups.hidden = true;
    if (garde.choix === choix) return;
    envoyer().catch(function () {
      return new Promise(function (ok) { setTimeout(ok, 2000); }).then(function () { return envoyer(); });
    }).catch(function () { oups.hidden = false; });
  }
  function repondre(n, auClic) { choix = n; montrer(String(n), auClic); noter(); }

  zone.querySelectorAll("[data-reponse]").forEach(function (b) {
    b.addEventListener("click", function () {
      var n = Number(b.getAttribute("data-reponse"));
      history.replaceState(null, "", "?bienvenue=" + n);
      repondre(n, true);
    });
  });
  oups.querySelector("button").addEventListener("click", noter);
  form.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var texte = mot.value.trim();
    if (!texte) { mot.focus(); return; }
    if (garde.mot) {
      garde.rang = (garde.rang || 1) + 1; garde.mot = false;
      garde.id = garde.abo ? "kit-" + garde.abo + "-" + garde.rang : hasard();
    }
    rate.hidden = true; bouton.disabled = true; bouton.textContent = "Un instant\\u2026";
    envoyer(texte).then(function () {
      garde.mot = true; garder();
      mot.value = ""; oups.hidden = true; montrer("envoye", true);
    }).catch(function () { rate.hidden = false; }).then(function () { bouton.disabled = false; bouton.textContent = "Envoyer"; });
  });

  var adresse = new URLSearchParams(location.search), n = Number(adresse.get("bienvenue")) || 0, abo = adresse.get("abo");
  if (abo !== null) {
    var connu = /^[0-9]{1,20}$/.test(abo);
    if (connu && garde.abo !== abo) garde = { abo: abo, id: "kit-" + abo };
    if (!connu || garder()) history.replaceState(null, "", n ? "?bienvenue=" + n : location.pathname);
  }
  form.querySelector(garde.abo ? "[data-connue]" : "[data-inconnue]").hidden = false;
  if (zone.querySelector('[data-reponse="' + n + '"]')) repondre(n); else montrer("question");
})();
</script>""" % SONDAGE_URL


def sondage(en_tete, pied):
    signature = '<p class="rf-signature">Camélia</p>'

    def ecran(cle, onglet, titre, suite):
        return (f'<div data-ecran="{cle}" data-titre="{onglet} · Papier Pivoine" hidden>\n'
                f'  <h1 class="rf-titre rf-titre-grand" tabindex="-1">{titre}</h1>\n{suite}\n</div>')

    boutons = "\n".join(f'<li><button type="button" class="rf-sondage-choix" data-reponse="{n}"><b>{n}</b><span>{reponse}</span></button></li>'
                        for n, (reponse, _, _) in enumerate(SONDAGE_REPONSES, 1))
    ecrans = [ecran("question", "Une petite question", f"Qu'est-ce qui te pèse le{NBSP}plus en ce moment ?", f'''  <ol class="rf-sondage-liste">
{boutons}
  </ol>
  <p class="rf-note">Clique juste sur ta réponse, ou réponds à mon mail avec tes mots si tu préfères. Ça me fait toujours plaisir de te lire.</p>''')]
    for n, (_, pour, texte) in enumerate(SONDAGE_REPONSES, 1):
        if texte:
            texte = re.sub(r"\b(jour|page|semaine) (\d)", r"\1" + NBSP + r"\2", texte)
            ecrans.append(ecran(n, "Merci", 'Merci, <span class="rf-s">c\'est noté</span>', f'''  <p class="rf-lead">Ça m'aide à t'écrire des newsletters qui te ressemblent.</p>
  <div class="rf-sondage-suite">
    <p class="rf-sur">{pour}</p>
    <p>{texte}</p>
    <a class="rf-btn rf-btn-plein" href="{SEMAINE_ADRESSE}">Ouvrir ma première semaine</a>
  </div>
  {signature}'''))
    ecrans.append(ecran(6, "Merci", '<span class="nw">Merci de me</span> <span class="rf-s">l\'avoir dit</span>', f'''  <p class="rf-lead">Tu n'es pas la seule à avoir choisi cette réponse. Si tu veux m'en dire plus, réponds simplement à mon mail, ça me fait toujours plaisir de te lire.</p>
  {signature}'''))
    ecrans.append(ecran(7, "Raconte-moi", 'Raconte-<span class="rf-s">moi</span>', '''  <p class="rf-lead">Écris ici, aussi peu ou autant que tu veux.</p>
  <form class="rf-sondage-mot">
    <label for="sondage-mot">Ton message</label>
    <textarea id="sondage-mot" maxlength="2000"></textarea>
    <p class="rf-micro" data-connue hidden>Je saurai que ce message vient de toi, mais je ne peux pas te répondre ici, alors si tu veux qu'on en parle toutes les deux, réponds plutôt à mon mail.</p>
    <p class="rf-micro" data-inconnue hidden>Ton message m'arrive sans ton nom ni ton adresse, alors si tu veux qu'on en parle toutes les deux, réponds plutôt à mon mail.</p>
    <p class="rf-err" role="alert" hidden>Oups, ça n'a pas pu être envoyé. Tu peux réessayer ?</p>
    <button type="submit" class="rf-btn rf-btn-plein">Envoyer</button>
  </form>'''))
    ecrans.append(ecran("envoye", "Merci", 'Merci de <span class="rf-s">m\'avoir écrit</span>', f'''  <p class="rf-lead">Ça me fait toujours plaisir de te lire, et ça m'aide à t'écrire des newsletters qui te ressemblent.</p>
  {signature}'''))
    corps = f'''
<section class="rf-sec rf-creme rf-court rf-sondage" id="sondage">
  <div class="rf-wrap rf-etroit rf-centre">
{chr(10).join(ecrans)}
<p class="rf-err rf-sondage-oups" id="sondage-oups" role="alert" hidden>Oups, ton vote n'a pas pu être enregistré. <button type="button">Réessayer</button></p>
<noscript><p class="rf-lead">Ton navigateur n'a pas pu noter ta réponse, mais tu peux simplement répondre à mon mail, ça me fait toujours plaisir de te lire.</p></noscript>
  </div>
</section>
{brut(SONDAGE_SCRIPT)}
'''
    return page("rf-page-sondage", "Une petite question · Papier Pivoine",
                "La question de mon e-mail de bienvenue : qu’est-ce qui te pèse le plus en ce moment ?",
                "/sondage/", "/assets/rf/og-papier-pivoine.jpg", corps, en_tete, pied, robots=True)


def atelier(en_tete, pied):
    note = "Tu recevras aussi ma newsletter. Désinscription en un clic, à tout moment."
    corps = f'''
<section class="rf-sec rf-hero rf-creme">
  <div class="rf-wrap rf-etroit rf-centre">
    {surtitre("L'Atelier · bientôt")}
    <h1 class="rf-titre rf-titre-hero">L'Atelier</h1>
    <p class="rf-lead">Mes petits cahiers faits à ma table, pliés et agrafés un par un.</p>
    <p>Ils ne sont pas encore en vente, et la lettre papier non plus. Si l'un des deux te fait envie, laisse-moi ton adresse : je te préviendrai en premier si je me lance.</p>
  </div>
  <div class="rf-wrap rf-attentes">
    <article class="rf-attente">
      <img src="{D.format('carnet-ouvert')}" width="900" height="909" alt="" loading="lazy">
      <p class="rf-sur">Les cahiers faits main</p>
      <h2 class="rf-titre rf-titre-carte">Mes petits <span class="rf-s">cahiers</span></h2>
      <p>Des cahiers d'activités imprimés chez moi, puis pliés et agrafés à la main, un par un.</p>
      {formulaire("rf-a1", "Préviens-moi", KIT_ATTENTE_CAHIERS or KIT_PARENTHESE, note, "rf-form-colonne")}
    </article>
    <article class="rf-attente">
      <img src="{D.format('coeur-aile')}" width="318" height="175" alt="" loading="lazy">
      <p class="rf-sur">La lettre papier</p>
      <h2 class="rf-titre rf-titre-carte">Une lettre, sur <span class="rf-s">papier</span></h2>
      <p>Une jolie lettre de ma part, dans ta boîte aux lettres. Je réfléchis encore à ce qu'il y aura dedans, au rythme et au prix.</p>
      {formulaire("rf-a2", "Préviens-moi", KIT_ATTENTE_LETTRE or KIT_PARENTHESE, note, "rf-form-colonne")}
    </article>
  </div>
</section>
<section class="rf-sec rf-sable">
  <div class="rf-wrap rf-duo">
    <div class="rf-duo-img">{eventail(petit=True)}</div>
    <div class="rf-duo-txt">
      {surtitre("En attendant")}
      <h2 class="rf-titre">Fais ton propre petit <span class="rf-s">livret</span></h2>
      <p class="rf-lead">Ma petite parenthèse, c'est dix activités à imprimer et un guide illustré pour les plier et les agrafer en un petit cahier A5.</p>
      <p><a class="rf-btn rf-btn-plein" href="/parenthese/">Je reçois mon cahier <span aria-hidden="true">→</span></a></p>
    </div>
  </div>
</section>
'''
    return page("rf-atelier", "L’Atelier · cahiers faits main et lettre papier · Papier Pivoine",
                "Mes petits cahiers faits à ma table, pliés et agrafés un par un, et une lettre sur papier : "
                "pas encore en vente. Laisse ton adresse pour être prévenue.",
                "/atelier/", "/assets/rf/og-papier-pivoine.jpg", corps, en_tete, pied)


def liens(en_tete, pied):
    """La page du lien de sa bio Instagram (noindex) : le cahier offert d'abord, puis la semaine offerte
    (Camélia, 9 déc. : « both », Mental Léger se vend par elle), puis les carnets. Du 18 au 31 déc. 2026,
    la trêve des confiseuses passe devant (son oui du 18 déc., 13:32), et elle seule est mise en avant."""
    cartes = [f'''<li class="rf-lien-carte rf-lien-cadeau">
  <img class="rf-lien-img" src="{P.format('01')}" width="720" height="1023" alt="" loading="lazy">
  <span class="rf-lien-txt"><span class="rf-chip rf-chip-decouvrir">Offert · pour commencer</span>
  <b>Ma petite parenthèse</b><span>Dix activités à imprimer pour souffler un peu, quand ta tête a besoin de calme.</span>
  <a class="rf-btn rf-btn-plein" href="/parenthese/">Je reçois mon cahier <span aria-hidden="true">→</span></a></span>
</li>''', '''<li class="rf-lien-carte rf-lien-semaine">
  <img class="rf-lien-img" src="/assets/rf/semaine/semaine-offerte-couverture.webp" width="360" height="506" alt="" loading="lazy">
  <span class="rf-lien-txt"><span class="rf-chip rf-chip-colorier">Offerte</span>
  <b>Ta première semaine d'écriture douce</b><span>Cinq jours pour vider ta tête, trier ce qui pèse et revenir au calme, cinq ou dix minutes chacun. 23 pages à imprimer ou à remplir à l'écran, dans ta boîte mail tout de suite.</span>
  <a class="rf-btn rf-btn-plein" href="/semaine-offerte/">Je reçois ma semaine <span aria-hidden="true">→</span></a></span>
</li>''']
    if PARENTHESE_EN_PAUSE:  # le cahier attend son e-mail de livraison : la semaine offerte devient le cadeau du haut
        cartes = [cartes[1].replace("rf-lien-carte rf-lien-semaine", "rf-lien-carte rf-lien-cadeau rf-lien-semaine")
                           .replace(">Offerte</span>", ">Offerte · pour commencer</span>")]
    if treve_en_cours():  # la trêve d'abord, et une seule carte mise en avant
        cartes[0] = cartes[0].replace("rf-lien-carte rf-lien-cadeau", "rf-lien-carte", 1)
        cartes.insert(0, f'''<li class="rf-lien-carte rf-lien-cadeau rf-lien-treve">
  <img class="rf-lien-img" src="{T.format('couverture')}" width="720" height="1018" alt="" loading="lazy">
  <span class="rf-lien-txt"><span class="rf-chip rf-chip-decouvrir">Offert · du 25 au 31 décembre</span>
  <b>La trêve des confiseuses</b><span>Sept petits cadeaux à ouvrir un par un, en solo ou bien entourée : pour t'amuser, et te faire du bien au passage.</span>
  <a class="rf-btn rf-btn-plein" href="/treve/">Je reçois mon livret <span aria-hidden="true">→</span></a></span>
</li>''')
    for c in ordre_livres():
        l = LIVRES[c]
        cartes.append(f'''<li class="rf-lien-carte">
  <img class="rf-lien-img rf-lien-couv" src="{l['img']}" width="600" height="900" alt="" loading="lazy">
  <span class="rf-lien-txt"><span class="rf-chip rf-chip-jouer">Carnet d'activités · 14,95 €</span>
  <b>{l['titre']}</b><span>{l['ligne']}</span>
  <a class="rf-btn rf-btn-trait" href="{l['url']}">Découvrir le carnet</a></span>
</li>''')
    if CARNET_BIENTOT:
        cartes.append(f'''<li class="rf-lien-carte">
  <img class="rf-lien-img rf-lien-dessin" src="{D.format('carnet-ouvert')}" width="900" height="909" alt="" loading="lazy">
  <span class="rf-lien-txt"><span class="rf-chip rf-chip-colorier">Bientôt · en janvier</span>
  <b>Le carnet de celle qui ressent tout</b><span>Un journal guidé, avec 52 jeux d'écriture douce rangés par saison. Je l'annoncerai d'abord dans ma newsletter.</span>
  <a class="rf-btn rf-btn-trait" href="/#bientot">En savoir plus</a></span>
</li>''')
    if ATELIER_EN_LIGNE:
        cartes.append(f'''<li class="rf-lien-carte">
  <img class="rf-lien-img rf-lien-dessin" src="{D.format('petite-maison')}" width="360" height="162" alt="" loading="lazy">
  <span class="rf-lien-txt"><span class="rf-chip rf-chip-ecrire">Bientôt</span>
  <b>L'Atelier</b><span>Mes petits cahiers faits à ma table, pliés et agrafés un par un, et une lettre sur papier.</span>
  <a class="rf-btn rf-btn-trait" href="/atelier/">Être prévenue</a></span>
</li>''')
    cartes.append('''<li class="rf-lien-carte rf-lien-simple">
  <span class="rf-lien-txt"><span class="rf-chip rf-chip-ecrire">Gratuit</span>
  <b>Ma newsletter</b><span>Un thème de saison, un exercice d'écriture guidé, mes réflexions et mes nouvelles.</span>
  <a class="rf-btn rf-btn-trait" href="/newsletter/">Recevoir la newsletter</a></span>
</li>
<li class="rf-lien-carte rf-lien-simple">
  <span class="rf-lien-txt"><span class="rf-chip rf-chip-jouer">Le programme · 67 €</span>
  <b>Mental Léger</b><span>Six semaines d'écriture pour alléger ton esprit. 80 pages à imprimer ou à remplir à l'écran, et une petite appli qui te dit quelle page ouvrir.</span>
  <a class="rf-btn rf-btn-trait" href="/ecriture/">Découvrir le programme</a></span>
</li>''')
    corps = f'''
<section class="rf-sec rf-creme rf-court rf-liens">
  <div class="rf-wrap rf-etroit rf-centre">
    <h1 class="rf-titre rf-titre-grand">Pour quand ta tête est <span class="rf-s">trop pleine</span></h1>
    <p class="rf-lead">De l'écriture douce pour les femmes hypersensibles et introverties. Un stylo, quelques minutes, et une page rien qu'à toi.</p>
  </div>
  <div class="rf-wrap rf-etroit">
    <ul class="rf-liens-liste">
{"".join(cartes)}
    </ul>
    <p class="rf-centre"><a class="rf-lien" href="/">Tout l'univers Papier Pivoine</a></p>
  </div>
</section>
'''
    return page("rf-liens-page", "Mes liens · Papier Pivoine",
                "Le cahier offert, la semaine offerte, les carnets d’activités, la newsletter et Mental Léger de Papier Pivoine.",
                "/liens/", "/assets/rf/og-papier-pivoine.jpg", corps, en_tete, pied, robots=True)


# ── Construire, puis finir ────────────────────────────────────────────────────
# « Ce qu'elles en disent » sur /mon-cocon-d-hiver/ : la vidéo et la légende de chaque créatrice
# (TEMOIGNAGES, « Collaborators' words about the books »). Les légendes restent mot pour mot,
# telles qu'elles les ont écrites, sans typographie ajoutée (Camélia, 9 déc. : « keep the wording
# exactly as it is »). La vidéo de Sarah est hébergée sur le site (son accord du 29 nov.).
AVIS_HIVER = [
    dict(compte="readandcie", lien="https://www.instagram.com/readandcie/",
         video="/assets/rf/avis/readandcie-mon-cocon-d-hiver.mp4",
         affiche="/assets/rf/avis/readandcie-mon-cocon-d-hiver.webp",
         largeur=360, hauteur=640, forme="portrait",
         nom_video="La vidéo de @readandcie sur Mon cocon d’hiver",
         mention="en collaboration avec Papier Pivoine",
         extrait="Lorsque j'ai reçu ce carnet et que j'ai pris le temps de le découvrir, j'ai tout de suite compris que j'allais prendre du plaisir.",
         legende=[
             "Lorsque j'ai reçu ce carnet et que j'ai pris le temps de le découvrir, j'ai tout de suite compris que j'allais prendre du plaisir.",
             "Entre le travail d'écriture autour de soi, les petits quiz hivernaux, ce carnet est une véritable invitation à prendre soin de soi.",
             "J'y ai découvert un univers rempli de douceur et de bienveillance, qui est la pour nous aider à relâcher la pression, à mieux nous connaître, et à nous accorder un moment rien qu'à nous.",
             "C'est un concept qui peut convenir à beaucoup de personnes, (et pas uniquement aux plus anxieuses).",
             "C'est aussi une très jolie idée de cadeau à glisser sous le sapin à Noël.",
         ]),
    # Ses publications regroupées en une vidéo par Camélia (fichier du 9 déc.), partenariat payé.
    dict(compte="jedecouvreetjetenparle", lien="https://www.instagram.com/jedecouvreetjetenparle/",
         video="/assets/rf/avis/jedecouvreetjetenparle-mon-cocon-d-hiver.mp4",
         affiche="/assets/rf/avis/jedecouvreetjetenparle-mon-cocon-d-hiver.webp",
         largeur=720, hauteur=720, forme="carre",
         nom_video="Les publications de @jedecouvreetjetenparle sur Mon cocon d’hiver, regroupées en vidéo",
         mention="partenariat rémunéré",
         extrait="Coup de cœur absolu pour ce carnet !",
         legende=[
             "Coup de cœur absolu pour ce carnet !",
             "Je le recommande les yeux fermés !",
             "C'est un compagnon idéal, tout en douceur, pour s'accorder une pause, s'ancrer dans l'instant présent et cultiver sa sensibilité.",
             "Il mêle des moments de détente créative (coloriage, jeux) et des pauses d'introspection.",
             "Véritable refuge pour l'esprit, il offre des espaces d'écriture parfaits pour déposer son trop-plein et structurer ses pensées.",
             "C'est un espace de liberté et d'authenticité totale",
         ]),
]


def _video_avis(a):
    return (f'<div class="rf-avis-video rf-avis-{a["forme"]}"><video controls playsinline preload="none" '
            f'width="{a["largeur"]}" height="{a["hauteur"]}" poster="{a["affiche"]}" aria-label="{a["nom_video"]}">'
            f'<source src="{a["video"]}" type="video/mp4"></video></div>')


# Les avis Amazon de Le cocon d'automne (captures de Camélia, 9 déc.), mot pour mot : titre et texte tels
# qu'Amazon les affiche, le prénom (ou le pseudo) tel qu'il apparaît, la date, les 5 étoiles que chacune a données
# (Camélia, 9 déc.) ; jamais « Achat vérifié ». Sur l'accueil depuis le 9 déc. ; sur /le-cocon-dautomne/ et
# /activites/ depuis le 18 déc. (Camélia, 10 h 31 : « Please add all the autumn book Amazon reviews on all the
# relevant pages of my 2 websites »).
AVIS_AMAZON_AUTOMNE = [
    dict(nom="Véronique", date="10 novembre 2026", etoiles=5,
         titre="Un rituel chaque ~ une parenthèse à s’offrir",
         texte=["Ce carnet m’apporte énormément au quotidien. Il me permet de faire une pause, de prendre un moment rien que pour moi et de me recentrer. J’aime beaucoup son côté joliment décoré, tout en restant simple et agréable à utiliser. J’étais justement à la recherche d’un outil du quotidien qui soit à la fois joli, pratique et épuré, quelque chose dont je ne me lasse pas au fil du temps. Et c’est exactement ce que j’ai trouvé avec ce carnet. Il est devenu un petit rendez-vous avec moi-même que j’apprécie chaque jour."]),
    dict(nom="La dévoreuses de livres", date="19 novembre 2026", etoiles=5,
         titre="Un vrai moment pour soi",
         texte=["C'est une très belle découverte. J'étais un peu sceptique au départ mais finalement j'adore car c'est vraiment un carnet cocooning...et j'en avais bien besoin. Il y a des jeux du coloriage de l'écriture et c'est vraiment ça qui est super. Très différent des autres carnets. D'ailleurs je vais m'acheter les autres carnets également 🥰"]),
    dict(nom="Elodie", date="12 novembre 2026", etoiles=5,
         titre="Une parenthèse bien-être",
         texte=["Ce carnet aurait pu s'appeler \"un temps pour soi\"", "Une véritable parenthèse qui fait du bien 🥰"]),
]


# L'avis Amazon de Mon cocon d'hiver (capture de Camélia, 18 déc., 08 h 27 : « Please add this winter book Amazon review
# on all the relevant pages of my 2 websites »), mot pour mot comme Amazon l'affiche : ses apostrophes droites, ses
# trois points sans espace, « Pleins », son émoji (le cœur rose 🩷) ; le pseudo tel qu'il apparaît, la date, ses 5 étoiles ;
# jamais « Achat vérifié » (TEMOIGNAGES, « Amazon reviews »). Sur l'accueil, /mon-cocon-d-hiver/ et /activites/.
AVIS_AMAZON_HIVER = [
    dict(nom="louloute28", date="16 décembre 2026", etoiles=5,
         titre="Le cadeau idéal pour une hypersensible 🩷",
         texte=["Le livre est vraiment bien réalisé. Destiné aux hypersensibles mais pas que. Pleins de petits jeux, de "
                "coloriages, d'activités...j'adore m'y plonger chaque soir après une longue journée. Un cadeau à se faire "
                "ou à faire 🩷"]),
]


def _sans_coupure_emoji(t):
    """Une seule retouche de mise en page, comme pour Hildr : une espace insécable avant l'émoji final,
    pour qu'il ne parte pas seul à la ligne."""
    for e in ("🩷", "🥰", "🙏🏻"):
        t = t.replace(" " + e, "\u00a0" + e)
    return t


def carte_amazon(v):
    return (f'<figure class="rf-amazon">{etoiles(v["etoiles"])}'
            f'<p class="rf-amazon-titre">{_sans_typo(_sans_coupure_emoji(v["titre"]))}</p>'
            f'<blockquote>{"".join("<p>" + _sans_typo(_sans_coupure_emoji(p)) + "</p>" for p in v["texte"])}</blockquote>'
            f'<figcaption><span class="rf-amazon-nom">{_sans_typo(v["nom"])}</span> · avis Amazon du {v["date"]}</figcaption></figure>')


def bloc_amazon_seul(avis, titre_livre=""):
    """Un avis Amazon seul, centré, avec la phrase sous lui (au singulier quand il n'y en a qu'un)."""
    note = "Avis laissés sur Amazon, recopiés tels quels." if len(avis) > 1 else "Avis laissé sur Amazon, recopié tel quel."
    return (f'<div class="rf-amazon-seul">{titre_livre}{"".join(carte_amazon(v) for v in avis)}'
            f'<p class="rf-amazon-note">{note}</p></div>')


def bloc_amazon_grille(avis, titre_livre="", classe=""):
    """Plusieurs avis Amazon côte à côte (trois colonnes sur ordinateur, une sur téléphone), avec la phrase dessous."""
    return (f'<div class="rf-amazon-seul rf-amazon-plusieurs{classe}">{titre_livre}'
            f'<div class="rf-amazon-trio">{"".join(carte_amazon(v) for v in avis)}</div>'
            f'<p class="rf-amazon-note">Avis laissés sur Amazon, recopiés tels quels.</p></div>')


# Les mots de Hildr sur la newsletter (sa réponse à la newsletter #93 ; son accord du 11 déc. pour le site,
# TEMOIGNAGES ; son prénom : Camélia, 11 déc., 19 h 10, « with her first name »). Mot pour mot, ses deux
# lignes telles qu'elle les a écrites, avec ses apostrophes droites, son émoji et sans point après « douceur ».
# Une seule retouche de mise en page : une espace insécable avant l'émoji, pour qu'il ne parte pas seul à la ligne.
# Sur /newsletter/, en grand après Véronique, Virginie et Nathalie, juste avant « Je veux la recevoir aussi ».
MOT_HILDR = dict(
    nom="Hildr",
    lignes=["C'est toujours un plaisir de lire tes newsletters. Et je fais toujours en sorte de ne les ouvrir et les "
            "lire que lorsque des conditions de calme et de temps disponibles sont réunies, afin d'en profiter "
            "pleinement, et par la même occasion de profiter pour moi, de m'accorder ce temps pour moi 😊",
            "Merci pour tous ces moments de douceur"],
)
QS_NEWSLETTER = re.compile(r'(<div class="qs">.*?</blockquote>)(\s*</div>)', re.S)


def mot_hildr(sortie, erreurs):
    page = sortie / "newsletter" / "index.html"
    t = page.read_text(encoding="utf-8") if page.exists() else ""
    if f"<cite>{MOT_HILDR['nom']}</cite>" in t:
        return
    texte = "<br>".join(html.escape(ligne, quote=False) for ligne in MOT_HILDR["lignes"])
    bloc = (f'\n      <blockquote class="quote rv quote-large">« {texte} »'
            f'<cite>{MOT_HILDR["nom"]}</cite></blockquote>')
    nt, n = QS_NEWSLETTER.subn(lambda m: m.group(1) + bloc + m.group(2), t, count=1)
    if n != 1:
        erreurs.append("refonte : « Ce qu'elles en disent » (div.qs) introuvable sur /newsletter/, mots de Hildr non ajoutés")
        return
    page.write_text(nt, encoding="utf-8")


# Les mots laissés dans le sondage de décembre (la newsletter sur papier, 6 déc.), anonymes et signés « une lectrice ».
# Camélia, 26 déc. : à 12 h 07 « 2 then » (citer de courtes phrases exactes), puis à 13 h 09 « Yes » à ces phrases et à
# leurs places (TEMOIGNAGES, « December's poll, quoted « une lectrice » »). Mot pour mot : les apostrophes de chacune, sa
# ponctuation, son orthographe, et « […] » là où du texte est laissé de côté. Seule retouche, de mise en page : quelques
# espaces insécables, pour qu'un émoji, un « ! » ou un dernier mot ne parte pas seul à la ligne. Jamais d'étoiles, jamais
# « avis ».
MOTS_SONDAGE = dict(
    # /newsletter/, après Hildr, juste avant « Je veux la recevoir aussi »
    sourire="[…] j’attends avec impatience à chaque fois votre newsletter et quand je vois votre nom apparaître dans ma "
            "boîte de réception cela me donne le sourire avant même d’ouvrir votre mail",
    # /newsletter/, à côté de l'exercice d'octobre, sous « Ou simplement à lire. »
    assidue="Même si je ne suis pas assidue quant à l’écriture, je lis tes mails avec plaisir. J’apprécie tout "
            "particulièrement leur côté bienveillant et chaleureux. Un grand merci 🙏🏻💕",
    # l'accueil, sous Virginie et Nathalie
    bonheur="je t'apprécie beaucoup Camélia, tu as l'art d'apporter du bonheur !",
    # /le-cocon-dautomne/, sous les avis Amazon et à part d'eux
    automne="[…] J'ai acheté également ton carnet \"le cocon d'automne\" et j'adore m'y plonger tous les jours pour prendre "
            "un moment à moi. […]",
)


def mot_sondage(cle):
    t = _sans_coupure_emoji(MOTS_SONDAGE[cle]).replace(" !", NNBSP + "!")
    return _sans_typo(t.replace("d’ouvrir votre mail", f"d’ouvrir{NBSP}votre{NBSP}mail"))


SUITE_EXTRAIT = re.compile(r'(<p>À la fin, je te demande ce que tu en as pensé\.[^<]*</p>)(\s*</div>)')


def mots_sondage_newsletter(sortie, erreurs):
    """/newsletter/ : un mot en grand après celui de Hildr, et un autre à côté de l'extrait, là où finit l'exercice."""
    page = sortie / "newsletter" / "index.html"
    t = page.read_text(encoding="utf-8") if page.exists() else ""
    if "<cite>Une lectrice</cite>" in t:
        return
    grand = (f'\n      <blockquote class="quote rv quote-large">«{NNBSP}{_debrut(mot_sondage("sourire"))}{NNBSP}»'
             f'<cite>Une lectrice</cite></blockquote>')
    petit = (f'\n      <p class="mini">«{NNBSP}{_debrut(mot_sondage("assidue"))}{NNBSP}» <span>Une lectrice</span></p>')
    ancre = f"<cite>{MOT_HILDR['nom']}</cite></blockquote>"
    nt, n = SUITE_EXTRAIT.subn(lambda m: m.group(1) + petit + m.group(2), t, count=1)
    if n != 1 or t.count(ancre) != 1:
        erreurs.append("refonte : les mots de Hildr ou la fin de l'extrait introuvables sur /newsletter/, mots du sondage non ajoutés")
        return
    page.write_text(nt.replace(ancre, ancre + grand, 1), encoding="utf-8")


def avis_carnets(sortie, lien_css, erreurs):
    """/activites/ : sous les trois carnets, l'avis Amazon de Mon cocon d'hiver (Camélia, 18 déc., 8 h 27) et les vidéos
    des deux créatrices (10 h 55), puis les trois avis de Le cocon d'automne (10 h 31), dans l'ordre de l'accueil."""
    page = sortie / "activites" / "index.html"
    if not ((AVIS_AMAZON_HIVER or AVIS_AMAZON_AUTOMNE or AVIS_HIVER) and page.exists()):
        return
    t = page.read_text(encoding="utf-8")
    if 'rf-amazon-carnets' in t:
        return
    ancre = ' <div class="pf-soon">'
    if t.count(ancre) != 1:
        erreurs.append("refonte : la fin des trois carnets (div.pf-soon) introuvable sur /activites/, avis Amazon non ajoutés")
        return
    blocs = []
    if AVIS_AMAZON_HIVER:
        titre = ('<h3 class="rf-amazon-livre"><cite>Mon cocon d’hiver</cite>, sur Amazon'
                 + (' et sur Instagram' if AVIS_HIVER else '') + '</h3>')
        blocs.append(bloc_amazon_seul(AVIS_AMAZON_HIVER, titre).replace('class="rf-amazon-seul"', 'class="rf-amazon-seul rf-amazon-carnets"', 1))
    if AVIS_HIVER:
        blocs.append(f'<div class="rf-avis-carnets">{cartes_avis_mini(AVIS_HIVER)}</div>')
    if AVIS_AMAZON_AUTOMNE:
        titre = '<h3 class="rf-amazon-livre"><cite>Le cocon d’automne</cite>, sur Amazon</h3>'
        blocs.append(bloc_amazon_grille(AVIS_AMAZON_AUTOMNE, titre, " rf-amazon-carnets"))
    bloc = _debrut("\n ".join(blocs))
    t = t.replace(ancre, " " + bloc + "\n" + ancre, 1)
    if lien_css not in t:
        t = t.replace("</head>", lien_css + "\n</head>", 1)
    page.write_text(t, encoding="utf-8")


def mot_automne():
    """Le mot du sondage sur le carnet d'automne : une carte à part, sous les avis Amazon, signée « Une lectrice » comme
    les autres, sans dire d'où il vient (Camélia, 26 déc., 13 h 51). On ne le prend pas pour un avis Amazon : chacun
    d'eux porte ses étoiles et « avis Amazon du … », et cette carte n'a ni l'un ni l'autre."""
    return (f'<div class="rf-amazon-seul rf-mot-sondage"><figure class="rf-amazon"><blockquote><p>«{NNBSP}'
            f'{mot_sondage("automne")}{NNBSP}»</p></blockquote><figcaption><span class="rf-amazon-nom">Une lectrice</span>'
            f'</figcaption></figure></div>')


def avis_automne(sortie, lien_css, erreurs):
    """/le-cocon-dautomne/ : ses trois avis Amazon (Camélia, 18 déc., 10 h 31), juste avant « Tu te demandes peut-être »,
    comme sur /mon-cocon-d-hiver/ où « Ce qu'elles en disent » vient avant les questions ; puis, à part, le mot du sondage."""
    page = sortie / "le-cocon-dautomne" / "index.html"
    if not (AVIS_AMAZON_AUTOMNE and page.exists()):
        return
    t = page.read_text(encoding="utf-8")
    if "rf-amazon-plusieurs" in t:
        return
    ancre = "<!-- 9 · QUESTIONS -->"
    if t.count(ancre) != 1:
        erreurs.append("refonte : « Tu te demandes peut-être » introuvable sur /le-cocon-dautomne/, avis Amazon non ajoutés")
        return
    section = ('<!-- AVIS AMAZON (Camélia, 18 déc.) -->\n'
               '<section class="tint-rose rf-avis-automne" id="elles-en-parlent">\n <div class="wrap">\n'
               '  <div class="narrow center">\n'
               '   <span class="eyebrow"><span class="nl-brin" aria-hidden="true"></span><br>Sur Amazon</span>\n'
               '   <h2>Ce qu’elles en disent</h2>\n  </div>\n'
               f'  {_debrut(bloc_amazon_grille(AVIS_AMAZON_AUTOMNE))}\n  {_debrut(mot_automne())}\n </div>\n</section>\n\n')
    t = t.replace(ancre, section + ancre, 1)
    if lien_css not in t:
        t = t.replace("</head>", lien_css + "\n</head>", 1)
    page.write_text(t, encoding="utf-8")


def _sans_typo(t):
    return brut(html.escape(t, quote=False))


# Les étoiles qu'elle a vraiment données sur Amazon (Camélia, 9 déc. : « Yes please »), en miel, jamais une moyenne.
ETOILE = ('<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M12 2.6l2.85 6.03 6.62.78-4.9 '
          '4.53 1.3 6.54L12 17.2l-5.87 3.28 1.3-6.54-4.9-4.53 6.62-.78z"/></svg>')


def etoiles(n):
    vides = ETOILE.replace("<svg ", '<svg class="rf-etoile-vide" ')
    return f'<p class="rf-amazon-etoiles" role="img" aria-label="{n} étoiles sur 5">{ETOILE * n}{vides * (5 - n)}</p>'


def cartes_avis_mini(avis):
    """Les petites cartes des créatrices : la vidéo, une phrase entière de leur légende, leur @ et la mention de la collaboration."""
    return "".join(
        f'<figure class="rf-avis-mini">{_video_avis(a)}<figcaption>'
        f'<blockquote>« {_sans_typo(a["extrait"])} […] »</blockquote>'
        f'<p class="rf-avis-qui"><a href="{a["lien"]}" target="_blank" rel="noopener">@{a["compte"]}</a></p>'
        f'<p class="rf-avis-mention">{a["mention"]}</p></figcaption></figure>'
        for a in avis)


def avis_accueil():
    """La section de l'accueil : les deux vidéos (une phrase entière de chaque légende), puis les avis Amazon de l'automne."""
    cartes = cartes_avis_mini(AVIS_HIVER)
    amazon = "".join(carte_amazon(v) for v in AVIS_AMAZON_AUTOMNE)
    return f'''
<section class="rf-sec rf-creme" id="avis">
  <div class="rf-wrap">
    <div class="rf-tete">
      {surtitre("Sur Instagram et sur Amazon")}
      <h2 class="rf-titre">Ce qu'elles disent des <span class="rf-s">carnets</span></h2>
    </div>
    <h3 class="rf-avis-livre"><cite>Mon cocon d'hiver</cite>, sur Amazon et sur Instagram</h3>
    {bloc_amazon_seul(AVIS_AMAZON_HIVER) if AVIS_AMAZON_HIVER else ""}
    <div class="rf-avis-accueil">{cartes}</div>
    <p class="rf-centre"><a class="rf-lien" href="/mon-cocon-d-hiver/#elles-en-parlent">Découvrir Mon cocon d'hiver</a></p>
    <h3 class="rf-avis-livre rf-avis-livre-2"><cite>Le cocon d'automne</cite>, sur Amazon</h3>
    <div class="rf-amazon-grille">{amazon}</div>
    <p class="rf-note">Avis laissés sur Amazon, recopiés tels quels.</p>
    <p class="rf-centre"><a class="rf-lien" href="/le-cocon-dautomne/">Découvrir Le cocon d'automne</a></p>
  </div>
</section>
'''


def section_avis(avis, amazon=None):
    cartes = []
    for a in avis:
        legende = "".join(f"<p>{html.escape(ligne, quote=False)}</p>" for ligne in a["legende"])
        cartes.append(
            f'<figure class="rf-avis-carte">{_video_avis(a)}'
            f'<figcaption><blockquote class="rf-avis-legende">{legende}</blockquote>'
            f'<p class="rf-avis-qui"><a href="{a["lien"]}" target="_blank" rel="noopener">@{a["compte"]}</a></p>'
            f'<p class="rf-avis-mention">{a["mention"]}</p></figcaption></figure>')
    return (f'<section class="rf-avis" id="elles-en-parlent"><div class="wrap">'
            f'<h2>Ce qu’elles en <mark>disent</mark></h2>'
            f'{_debrut(bloc_amazon_seul(amazon)) if amazon else ""}'
            f'<div class="rf-avis-grille rf-avis-{len(avis)}">{"".join(cartes)}</div></div></section>\n')


EN_TETE = re.compile(r'<a class="skip".*?</header>', re.S)
PIED = re.compile(r'<footer class="site">.*?</footer>', re.S)


def construire(sortie, erreurs):
    modele = (sortie / "apropos" / "index.html").read_text(encoding="utf-8")
    haut, bas = EN_TETE.search(modele), PIED.search(modele)
    if not (haut and bas):
        erreurs.append("refonte : en-tête ou pied de page de /apropos/ introuvable")
        return []
    en_tete = haut.group(0).replace(' aria-current="page"', "").replace(" aria-current=page", "")
    pied = bas.group(0)

    # images et fichiers
    for sous in ("parenthese", "dessins", "semaine", "treve"):
        cible = sortie / "assets" / "rf" / sous
        cible.mkdir(parents=True, exist_ok=True)
        for f in (ICI / "img" / sous).glob("*.webp"):
            shutil.copy2(f, cible / f.name)
    for f in (ICI / "img").glob("og-*.jpg"):
        shutil.copy2(f, sortie / "assets" / "rf" / f.name)
    # Les images que Kit garde dans sa propre médiathèque (16 déc. 2026 : image du produit Mental Léger
    # et images de partage) : servies ici pour les donner à Kit ; on les ajoute, on ne les supprime pas.
    # (19 déc. 2026) Aussi les images que les pages Kit classiques chargent d'ici (blocs de Kit, sans HTML),
    # et les PDF offerts que Kit envoie (le fichier est donné à Kit depuis cette adresse, qu'aucune page ne lie).
    kit = sortie / "assets" / "rf" / "kit"
    kit.mkdir(parents=True, exist_ok=True)
    # (24 déc. 2026) Et la ligne de crédit des illustrations en image, pour les deux articles de camelianguyen.fr
    # dont tout le texte est en images (en vrai texte, Kit la prenait pour résumé dans la liste des articles).
    for motif in ("*.jpg", "*.pdf", "*.png"):
        for f in sorted((ICI / "img" / "kit").glob(motif)):
            shutil.copy2(f, kit / f.name)
    avis = sortie / "assets" / "rf" / "avis"
    avis.mkdir(parents=True, exist_ok=True)
    for f in (ICI / "avis").glob("*"):
        if f.suffix in (".mp4", ".webp"):
            shutil.copy2(f, avis / f.name)
    pdf = sortie / "parenthese" / "fichiers"
    pdf.mkdir(parents=True, exist_ok=True)
    for f in (ICI / "fichiers").glob("*.pdf"):
        shutil.copy2(f, pdf / f.name)
    # le livret de la trêve des confiseuses, tel qu'elle l'a envoyé (18 déc. 2026)
    (sortie / "treve" / "fichiers").mkdir(parents=True, exist_ok=True)
    if (TREVE / TREVE_PDF).exists():
        shutil.copy2(TREVE / TREVE_PDF, sortie / "treve" / "fichiers" / TREVE_PDF)
    else:
        erreurs.append(f"refonte : {TREVE_PDF} introuvable dans ajouts/refonte/treve/")
    # la semaine offerte de Mental Léger (24 déc. 2026) : ses trois versions et le guide du livret (25 déc.)
    (sortie / "semaine-offerte" / "fichiers").mkdir(parents=True, exist_ok=True)
    for nom in SEMAINE_FICHIERS:
        if (SEMAINE / nom).exists():
            shutil.copy2(SEMAINE / nom, sortie / "semaine-offerte" / "fichiers" / nom)
        else:
            erreurs.append(f"refonte : {nom} introuvable dans ajouts/refonte/semaine/")
    # Images des e-mails de bienvenue de Kit (9 déc. 2026) : les e-mails les chargent depuis
    # papierpivoine.fr/assets/emails/…, donc ne pas les supprimer ni les renommer.
    for f in (ICI / "emails").rglob("*"):
        if f.is_file() and f.suffix in (".jpg", ".png"):
            cible = sortie / "assets" / "emails" / f.relative_to(ICI / "emails")
            cible.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, cible)

    pages = {"index.html": accueil(en_tete, pied),
             "parenthese/index.html": parenthese(en_tete, pied),
             "parenthese/merci/index.html": merci(en_tete, pied),
             "parenthese/merci.html": merci(en_tete, pied),
             "parenthese/telechargement/index.html": telechargement(en_tete, pied),
             "parenthese/telechargement.html": telechargement(en_tete, pied),
             "liens/index.html": liens(en_tete, pied),
             # cachées : ni menu, ni pied de page, ni sitemap (lien seulement depuis Instagram)
             "treve/index.html": treve(en_tete, pied),
             "treve/merci/index.html": treve_merci(en_tete, pied),
             "treve/merci.html": treve_merci(en_tete, pied),
             "treve/telechargement/index.html": treve_telechargement(en_tete, pied),
             "treve/telechargement.html": treve_telechargement(en_tete, pied),
             "semaine-offerte/telechargement/index.html": semaine_telechargement(en_tete, pied),
             "semaine-offerte/telechargement.html": semaine_telechargement(en_tete, pied),
             # cachée aussi : les réponses de l'e-mail de bienvenue y mènent
             "sondage/index.html": sondage(en_tete, pied)}
    if ATELIER_EN_LIGNE or APERCU:
        pages["atelier/index.html"] = atelier(en_tete, pied)
    for chemin, contenu in pages.items():
        f = sortie / chemin
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(contenu, encoding="utf-8")

    plan = sortie / "sitemap.xml"
    xml = plan.read_text(encoding="utf-8")
    jour = datetime.date.today().isoformat()
    for chemin in ["/parenthese/"] + (["/atelier/"] if ATELIER_EN_LIGNE else []):
        if f"papierpivoine.fr{chemin}</loc>" not in xml:
            xml = xml.replace("</urlset>", f"  <url><loc>{SITE}{chemin}</loc><lastmod>{jour}</lastmod></url>\n</urlset>")
    plan.write_text(xml, encoding="utf-8")
    print(f"   {len(pages)} pages neuves (accueil, /parenthese/{', /atelier/' if 'atelier/index.html' in pages else ''})")
    return list(pages)


def _chemin_de(page, sortie):
    rel = str(page.relative_to(sortie)).replace("\\", "/")
    if rel == "index.html":
        return "/"
    return "/" + rel.removesuffix("index.html")


AC = ' aria-current="page"'


def menu(courant):
    items = [("/", "Accueil"), ("/activites/", "Carnets d’activités")]
    if ATELIER_EN_LIGNE:
        items.append(("/atelier/", "L’Atelier"))
    items += [("/semaine-offerte/", "Semaine offerte"), ("/newsletter/", "Newsletter"), ("/apropos/", "À propos"), ("/blog/", "Blog")]
    def actif(url):
        if url == "/":
            return courant == "/"
        return courant.startswith(url) or (url == "/activites/" and courant in ("/le-cocon-dautomne/", "/mon-cocon-d-hiver/", "/et-si/"))
    liens = "".join(f'<a href="{u}"{AC if actif(u) else ""}>{t}</a>' for u, t in items)
    cadeau = "/semaine-offerte/" if PARENTHESE_EN_PAUSE else "/parenthese/"
    if courant.startswith("/treve/") and treve_en_cours():  # sur les pages de la trêve, « Ton cadeau » mène à son livret, pas à un autre cadeau
        cadeau = "/treve/"
    cta = f'<a class="rf-cta" href="{cadeau}"{AC if courant.startswith(cadeau) else ""}>Ton cadeau</a>'
    return liens + cta


def decouvrir():
    items = ([] if PARENTHESE_EN_PAUSE else [("/parenthese/", "Ma petite parenthèse")]) + [("/activites/", "Carnets d’activités")]
    if ATELIER_EN_LIGNE:
        items.append(("/atelier/", "L’Atelier"))
    items += [("/ecriture/", "Programme d’écriture"), ("/semaine-offerte/", "La semaine offerte"),
              ("/7-permissions-pivoine/", "7 permissions PIVOINE"), ("/apropos/", "À propos"), ("/blog/", "Blog")]
    return "".join(f'<a href="{u}">{t}</a>' for u, t in items)


NAV = re.compile(r'(<nav class="(m?nav)"[^>]*>)(.*?)(</nav>)', re.S)
DECOUVRIR = re.compile(r'(<div class="pp-eyebrow">Découvrir</div><div class="fcol">)(.*?)(</div>)', re.S)


def finaliser(sortie, pages, erreurs):
    (sortie / "assets" / "nl" / "refonte.css").write_text((ICI / "refonte.css").read_text(encoding="utf-8"), encoding="utf-8")
    lien_css = f'<link rel="stylesheet" href="{CSS_URL}">'
    hiver = sortie / "mon-cocon-d-hiver" / "index.html"
    if AVIS_HIVER and hiver.exists():
        t = hiver.read_text(encoding="utf-8")
        ancre = '<section class="notes">'
        if 'class="rf-avis"' in t:
            pass
        elif ancre in t:
            t = t.replace(ancre, section_avis(AVIS_HIVER, AVIS_AMAZON_HIVER) + ancre, 1)
            if lien_css not in t:
                t = t.replace("</head>", lien_css + "\n</head>", 1)
            hiver.write_text(t, encoding="utf-8")
        else:
            erreurs.append("refonte : « Ce que tu te dis peut-être » introuvable sur /mon-cocon-d-hiver/, avis non ajoutés")
    avis_carnets(sortie, lien_css, erreurs)
    avis_automne(sortie, lien_css, erreurs)
    mot_hildr(sortie, erreurs)
    mots_sondage_newsletter(sortie, erreurs)
    menus = 0
    for p in pages:
        if not p.exists():
            continue
        t = p.read_text(encoding="utf-8")
        nt = t
        if lien_css in nt:  # la feuille des pages neuves en dernier, après celle du nouveau look
            nt = nt.replace(lien_css + "\n", "").replace(lien_css, "")
            nt = nt.replace("</head>", lien_css + "\n</head>", 1)
        courant = _chemin_de(p, sortie)
        if 'class="nav"' in nt or 'class="mnav"' in nt:
            nt = NAV.sub(lambda m: m.group(1) + menu(courant) + m.group(4), nt)
            menus += 1
        nt = DECOUVRIR.sub(lambda m: m.group(1) + decouvrir() + m.group(3), nt)
        if nt != t:
            p.write_text(nt, encoding="utf-8")
    print(f"→ refonte : feuille refonte.css, nouveau menu sur {menus} pages")
