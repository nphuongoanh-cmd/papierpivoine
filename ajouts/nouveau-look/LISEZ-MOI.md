# Le nouveau look de papierpivoine.fr (6 décembre 2026)

Appliqué à chaque publication par `.github/nouveau_look.py`, sur la copie publiée seulement.
`source/` (l'outil de design) n'est pas touché : une régénération ne défait rien.

- **Police :** Atelier Fleur seule, avec ses fichiers webfont (`polices/`). Aucune police de secours depuis le 19 décembre 2026 (Camélia : la famille Atelier Fleur seule, pas même EB Garamond) : les listes de polices finissent sur `serif`, que le navigateur ne montre que si les fichiers ne se chargent pas, et `font-display:block` évite qu'une autre police s'affiche un instant pendant le chargement. La publication s'arrête si un des six fichiers manque.
- **Couleurs :** encre #2B2521, pivoine profonde #C8645A, forêt #2F4A3A, papier #F5EFE6, sable #E9DCCF, poudre #EAD3CC.
- **Marques :** le « P » dans son disque pivoine (favicon, rond de l'en-tête) et « Papier *Pivoine* » (`marques/`).
- **Dessins :** chaque dessin du kit est remplacé par une image de même taille (`remplacements/`, mêmes chemins que dans `source/assets/`) :
  un objet de la collection HYGGE en pivoine profonde, le vrai produit, la vraie photo de Bao, ou rien.
  Les fichiers HYGGE sont sous licence Creative Market (commerciale) : on ne dépose ici que ces versions web recolorées.

## Les images de Mental Léger (16 décembre 2026)

La couverture, les pages, les captures de l'appli et les maquettes de Mental Léger montrent le programme dans le nouveau look
(la v4 du PDF, édition « Décembre 2026 · version 6 », et la version 21 de l'appli), avec les mêmes noms et les mêmes tailles que les anciennes :
- `remplacements/assets/landing/mental-leger/`, `…/semaine-offerte/`, `…/newsletter/img/` et `…/pp-2026/img/` (couverture, maquettes) ;
- directement dans `blog/` (l'image de la semaine offerte de quatre articles) et dans `ajouts/refonte/` (la carte de /liens/, l'image de l'e-mail de bienvenue 1) ;
- `ajouts/refonte/img/semaine/` et `…/dessins/meteo-*.webp` : des pages de la semaine offerte et la météo, pour les pages Kit de camelianguyen.fr (qui les chargeaient ailleurs).

## Les dessins (16 décembre 2026, plus tard le soir)

Sa demande : « 2 websites, Mental Léger, free week, Mental Léger application: use all the relevants, the best, the prettiest and the most aesthetic illustrations from these collections ».
Les dessins qui ne montraient pas ce que dit leur texte sont redessinés à partir de ses collections achetées, sous le même nom et à la même taille,
donc aucune page ne change et les pages Kit qui chargent ces fichiers suivent : plus de cœur ni de nœud ; l’enveloppe, le cadeau et la tasse pour les trois gestes ;
la tulipe pour l’ancien cœur ; la bulle, le téléphone, le parapluie, le puzzle (« Jouer »), le nuage de pensées, la feuille de papier ; le stylo, la tasse, le brin,
la bulle et le carnet dans la liste de la newsletter (Cartoon toolkit, un seul trait) ; trois feuilles pour la puce des listes (Decoration toolkit).
Le script : site_dessins.py, dans l’espace de travail de Claude. Les images de Mental Léger montrent ses nouveaux dessins (couronne, brins, boussole, arrosoir, bocal, globe).

## Passer à Atelier Fleur sur le site

La licence bureau (desktop) ne couvre pas le web. Une fois la licence **Webfont** achetée sur MyFonts pour papierpivoine.fr,
dépose ici, dans `polices/`, les quatre fichiers du kit webfont renommés exactement :

    atelier-fleur-regular.woff2
    atelier-fleur-italic.woff2
    atelier-fleur-bold.woff2
    atelier-fleur-bold-italic.woff2

puis publie (GitHub Desktop : Commit, Push). Le site passe à Atelier Fleur tout seul.
Ne dépose jamais les fichiers .otf de la licence bureau : le dépôt et le site sont publics.

## Revenir à l'ancien look

Dans `.github/nouveau_look.py`, mets `ACTIF = False`, puis publie.
