# Bakar Hills — site vitrine (bakarhills.be)

Site vitrine d'une entreprise belge de **rénovation**. Une seule page, en français et en anglais (`/en/`),
en HTML/CSS/JS pur, sans framework ni étape de build.

## Ce que fait l'entreprise (à respecter dans tous les textes)

- **Rénovation** : peinture (intérieur/extérieur), toiture (rénovation et réparation de
  couverture, **hors charpente**), châssis et portes (fenêtres, châssis, portes d'entrée,
  portes de garage), plomberie.
- **Techniques et maison connectée** : électricité, ventilation et VMC, caméras
  (vidéosurveillance), maison connectée (éclairage, chauffage, accès pilotés par téléphone).
- **Dépannage urgent**, pour locataires et propriétaires, dans ces mêmes métiers. Ne promettre ni délai
  ni « 24h/24 » tant que l'entreprise ne l'a pas confirmé.
- **Pas de showroom**, **pas de construction neuve**, **pas de charpente** : ne pas les
  réintroduire.

Phrase d'accroche actuelle (validée ; dire « logement », pas « maison » : on ne rénove pas que des maisons) :
« Toiture, peinture, châssis, plomberie, électricité, ventilation : Bakar Hills rénove votre
logement de A à Z. Et pour votre sécurité comme pour votre confort, nous posons caméras et
maison connectée. »

## Structure du dépôt

- `index.html` : tout le site (HTML + CSS + JS inline).
- `en/index.html` : version anglaise, **fabriquée** par `traduction/anglais.py` à partir de `index.html`.
  Ne jamais la modifier à la main.
- `traduction/` : le script et les traductions. Dossier bloqué par `.htaccess`, jamais servi.
- `img/maison/` : images et films de la maison connectée (environ 2,3 Mo en tout, à garder sous 3 Mo).
- `img/accueil/` : maison de jour de l'accueil (environ 140 Ko, à garder léger : chargée en premier).
- `blender/` : `maison.py` (construit la scène 3D et calcule les images) et `exporter.py` (prépare
  `img/maison/` et `img/accueil/`). Dossier bloqué par `.htaccess`, jamais servi.
- `.htaccess` : empêche le serveur de servir les fichiers internes (ce fichier, `.git`…).
- `CLAUDE.md` : ce document.

Le dépôt est déployé tel quel dans le dossier `www` de l'hébergement : tout fichier ajouté
ici devient public, sauf ceux bloqués par `.htaccess`. **Ne jamais committer de secret**
(mots de passe, URL du webhook OVH qui contient un jeton, clés API).

## Organisation de `index.html`

Le `<style>` du `<head>` ne contient que les variables et règles globales. Ensuite, chaque
section a son propre petit `<style>` juste avant son HTML. Le script est en bas de page.

Sections, dans l'ordre :

1. **En-tête fixe** (`.top`) : se cache au défilement vers le bas, barre de progression en haut.
   Jusqu'à 1120 px : bouton burger (`.burger`) qui ouvre le menu plein écran (`.mnav`).
2. **Héros** (`.hero`) : titre animé et la maison 3D de la démo, en plein jour (`.art`).
   Dans le titre, chaque mot montre ce qu'il dit : « rénové » en brique, réparée puis peinte au rouleau
   (`.brq`) ; « sécurisé » en blanc sur plaque bleue bordée du damier bleu et jaune de la police belge
   (`.pol`, pas de motif dans les lettres : illisible) ; « connecté » en trois morceaux reliés par un
   fil (`.net`). Le vrai texte du titre est dans `.vh` : modifier les deux ensemble. Animations en pause
   hors écran (classe `loin`).
   La maison :
   elle est d'abord abîmée (`.avant`), un balayage la rénove (`.renovee`), puis viennent la caméra,
   le wifi, les lumières et le téléphone, en rythme avec les pastilles « Rénové / Sécurisé /
   Connecté ». Images de `img/accueil/` superposées et animées en CSS ; l'animation attend les
   images (classe `wait`, 3 s au plus). Effet de profondeur à la souris (pointeur fin uniquement).
   Avec `prefers-reduced-motion` : maison finie, sans mouvement.
3. **Bandeau défilant** (`.ticker`) : liste des métiers en boucle (police Inter, un mot sur
   deux en vert). Le contenu est dupliqué deux fois pour la boucle : modifier les deux.
4. **Services** (`#services`) : deux familles de 4 lignes (`.row`). Chaque ligne a une icône
   SVG animée au survol et `data-service` : un clic coche le service correspondant dans le
   formulaire de devis.
5. **Dépannage** (`#depannage`) : 8 pannes (`.dep-c`), icône et titre seulement (pas d'explications). `data-urgent`
   choisit « Un dépannage urgent » dans le formulaire, `data-service` coche le métier.
6. **Démo maison connectée** (`#connectee`, fond sombre) : maison 3D (`.stage`) pilotée par trois
   scénarios (`.scn` : « J'arrive », « Je pars », « Bonne nuit ») et 7 interrupteurs (`.sw`,
   `role="switch"`) : éclairage, volets, garage, porte, caméras, chauffage, ventilation. On peut aussi
   toucher la maison (`.hot`, raccourcis à la souris ou au doigt ; les interrupteurs restent l'accès
   clavier). Température, humidité (65 % → 45 % quand la
   ventilation tourne) et consommation, valeurs d'illustration, en texte sous l'image. Pas d'alarme.
   - **Images fixes** `e?v?g?.webp` (éclairage, volets, garage : 0 fermé, 1 ouvert avec la voiture,
     2 ouvert et vide), dessinées dans un `<canvas>`. Le script anime lui-même volets, porte de garage
     et fenêtres entre deux images (`zones`, en pixels de l'image 1200 x 840).
   - **Calques** animés en CSS : caméra et faisceau, serrure, fumée, air, « z z z ».
   - **Films** `arrive.mp4` et `pars.mp4` (muets, 6,25 s, 24 i/s), chargés à l'approche de la section.
     `films[…].steps` donne l'image du film où chaque interrupteur bascule : à revoir si le film
     change. Toucher un interrupteur arrête le film et la maison reprend l'état affiché.
   - « J'arrive » se joue une fois à la première apparition. Avec `prefers-reduced-motion` : ni film ni
     mouvement, seulement les images fixes. Avec l'économie de données : pas de film automatique.
   - Sur mobile, la maison est collante au-dessus des interrupteurs (`position: sticky` ; le parent
     utilise `overflow: clip`, pas `hidden`, sinon le sticky casse).
7. **Réalisations** (`#realisations`) : galerie horizontale à scroll-snap, boutons
   précédent/suivant et flèches clavier (boutons masqués sur mobile). Les cartes sont des
   **emplacements vides** en attendant les vraies photos.
8. **Contact** (`#contact`) : coordonnées + formulaire (nom, contact, devis ou dépannage urgent,
   propriétaire ou locataire, cases des travaux, message).
9. **Pied de page**, puis **barre d'actions mobile** (`.dock` : « Appeler » + « Demander un
   devis ») visible après le héros et masquée quand le formulaire est à l'écran.

## Charte

- Fond `#F6F7F6`, encre `#15181B`, gris texte `#555B60`, lignes `#D9DDDB`.
- Accent vert sapin `#1E5B4A` (variable `--accent`), jaune chaud `#F2C14E` pour les lumières,
  section sombre `#12161A`.
- Titres : **Fraunces** (serif). Texte et bandeau : **Inter**. Chargées via Google Fonts.
- Pas d'emoji, pas de dégradés décoratifs. Icônes en SVG inline au trait.

## Règles à garder

- **Français** d'abord, puis anglais. Après toute modification de `index.html`, lancer
  `python traduction/anglais.py` : il refuse d'écrire tant qu'un texte n'est pas traduit. Le formulaire
  anglais prépare un message en français pour l'entreprise, avec « Langue du client : anglais ».
- Ton direct et concret, pas de jargon marketing.
- Ne pas inventer de chiffres, d'avis clients ou de réalisations : les manques restent des
  `[PLACEHOLDERS]` visibles.
- Accessibilité : vrais `<button>`/`<a>`/`<label>`, `aria-label` sur les boutons-icônes,
  contraste ≥ 4,5:1, cibles tactiles ≥ 44 px, `prefers-reduced-motion` respecté (règle
  globale dans le `<head>`).
- Responsive testé à 390 px (iPhone) et 1440 px. Aucun débordement horizontal.
- Garder le site léger : pas de framework, pas de bibliothèque d'animation, pas de build.

## Refaire la maison 3D

1. Calculer (Blender 5.2 ou plus ; carte graphique utilisée si elle existe) avec
   `blender --background --python blender/maison.py -- CLIP 1200 ECHANTILLONS DOSSIER IMAGES`,
   chaque clip dans son sous-dossier :
   - `etats/` : clip `etat`, images `512,513,514,515,516,517,518,519,772,773,774,775` ;
   - `calques/` : clip `calque`, images `0:9:1` ;
   - `films/` : clips `in` et `out`, images `0:150:1` ;
   - `jour/` (accueil) : clip `jour`, images `0:6:1`.
2. Préparer `img/maison/` avec `blender/exporter.py` (commandes en haut du fichier ; films à
   1500 kbit/s, clip `in` vers `arrive.mp4`, `out` vers `pars.mp4`).
   Accueil : `python blender/exporter.py accueil DOSSIER/jour img/accueil` (affiche les positions CSS).
3. Si le cadrage change, reprendre les positions CSS des calques (affichées par `exporter.py images`),
   les `.hot` et les `zones` du script.

La fin d'un film doit rester identique au début de l'autre et aux images fixes, sinon le raccord saute.
Dans un Blender ouvert (add-on MCP), `maison.py` crée une scène « Maison » sans rien supprimer.

## Reste à faire

- [ ] Remplacer les placeholders : `[TÉLÉPHONE]`, `[EMAIL DE CONTACT]`,
      `[ZONE D'INTERVENTION]`, `[N° TVA]` (contact + pied de page).
- [ ] Formulaire : renseigner `CONTACT_EMAIL` dans le script (ouvre un e-mail pré-rempli via
      `mailto:`). Il n'y a pas d'envoi côté serveur pour l'instant.
- [ ] Bouton « Appeler » de la barre mobile (`.d-call`) : remplacer `href="#contact"` par
      `href="tel:+32…"` une fois le numéro connu.
- [ ] Ajouter les vraies photos de chantier (galerie Réalisations + mosaïque du héros si
      besoin). Les compresser en WebP (~200–300 Ko, 1600–2000 px de large) dans un dossier
      `img/`.
- [ ] Éventuellement : version néerlandaise.

## Hébergement et mise en ligne

- **Domaine** : bakarhills.be (et www), enregistré chez **OVHcloud**.
- **Hébergement** : OVH « Pro », service `bakarhn.cluster130.hosting.ovh.net`,
  IPv4 `178.32.77.113`, PHP 8.4 (inutile ici, site statique).
- **DNS** (zone OVH) : `bakarhills.be` A → 178.32.77.113 et `www.bakarhills.be`
  A → 178.32.77.113. Ne pas remettre 213.186.33.5 (page d'attente OVH).
- **HTTPS** : certificat Let's Encrypt activé dans OVH (onglet Certificats SSL) pour les
  deux noms.
- **Ancien WordPress** : supprimé (module 1 clic). Sa base de données existe peut-être encore
  dans l'onglet Bases de données ; elle n'est pas utilisée.

### Déploiement (Git → OVH)

- Le site OVH `www` est lié à ce dépôt, branche **`main`** (Mes sites → « … » → Configure Git).
- Un **webhook GitHub** (Settings → Webhooks, événement push, `application/json`) prévient OVH
  à chaque push sur `main`, qui met alors `www` à jour tout seul. L'URL du webhook contient un
  jeton secret : elle est configurée dans GitHub, **ne pas la recopier ici**.
- Vérifier qu'un déploiement est passé : GitHub → Settings → Webhooks → Recent Deliveries
  (coche verte), ou OVH → Mes sites → « … » → Information about the last deployment.
- Si le webhook échoue (401 = URL incomplète) : OVH → Mes sites → « … » → **Deploy Git**
  pour forcer la mise à jour, puis recopier l'URL complète du webhook depuis Configure Git.
- Le dossier `www` doit rester géré uniquement par Git : ne pas y déposer de fichiers par FTP.

### Workflow conseillé

1. Modifier `index.html`, puis lancer `python traduction/anglais.py`.
2. Vérifier en local (ouvrir le fichier dans un navigateur, tester 390 px et 1440 px).
3. Commit sur `main`, push : le site se met à jour en ligne en environ une minute.
4. Contrôler sur https://bakarhills.be (en navigation privée, ou en 4G/5G si un cache DNS
   local traîne).
