# Bakar Hills — site vitrine (bakarhills.be)

Site vitrine d'une entreprise belge de **rénovation**. Une seule page, en français,
en HTML/CSS/JS pur, sans framework ni étape de build.

## Ce que fait l'entreprise (à respecter dans tous les textes)

- **Rénovation** : peinture (intérieur/extérieur), toiture (rénovation et réparation de
  couverture, **hors charpente**), châssis et portes (fenêtres, châssis, portes d'entrée,
  portes de garage), plomberie.
- **Techniques et maison connectée** : électricité, ventilation et VMC, caméras
  (vidéosurveillance), maison connectée (éclairage, chauffage, accès pilotés par téléphone).
- **Pas de showroom**, **pas de construction neuve**, **pas de charpente** : ne pas les
  réintroduire.

Phrase d'accroche actuelle (validée) :
« Toiture, peinture, châssis, plomberie, électricité, ventilation : Bakar Hills rénove votre
maison de A à Z. Et pour votre sécurité comme pour votre confort, nous posons caméras et
maison connectée. »

## Structure du dépôt

- `index.html` : tout le site (HTML + CSS + JS inline). C'est le seul fichier servi.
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
   Sur mobile (≤ 900 px) : bouton burger (`.burger`) qui ouvre le menu plein écran (`.mnav`).
2. **Héros** (`.hero`) : titre animé mot par mot, SVG d'une maison qui se dessine, se fait
   repeindre, reçoit une caméra puis se connecte à un téléphone. Effet de profondeur à la
   souris (pointeur fin uniquement). Les pastilles « Rénovée / Sécurisée / Connectée »
   s'allument en rythme.
3. **Bandeau défilant** (`.ticker`) : liste des métiers en boucle (police Inter, un mot sur
   deux en vert). Le contenu est dupliqué deux fois pour la boucle : modifier les deux.
4. **Services** (`#services`) : deux familles de 4 lignes (`.row`). Chaque ligne a une icône
   SVG animée au survol et `data-service` : un clic coche le service correspondant dans le
   formulaire de devis.
5. **Démo maison connectée** (`#connectee`, fond sombre) : 6 interrupteurs (`.sw`,
   `role="switch"`) qui pilotent la maison SVG (`.scene`) : fenêtres, caméra, chauffage
   (17° → 21° animé), verrou, volets roulants, ventilation. Ils s'allument tout seuls à la première
   apparition, sauf les volets (ils cacheraient les lumières). Une tuile « Consommation »
   (`.meter`) affiche des kW d'illustration recalculés selon ce qui est allumé. Deux boutons de scénario (`.scn` : « Je pars »,
   « Bonne nuit ») règlent tous les interrupteurs d'un coup.
   Sur mobile, la maison est collante au-dessus des interrupteurs (`position: sticky` ;
   le parent utilise `overflow: clip`, pas `hidden`, sinon le sticky casse).
6. **Réalisations** (`#realisations`) : galerie horizontale à scroll-snap, boutons
   précédent/suivant et flèches clavier (boutons masqués sur mobile). Les cartes sont des
   **emplacements vides** en attendant les vraies photos.
7. **Contact** (`#contact`) : coordonnées + formulaire de devis (nom, contact, cases des
   travaux, message).
8. **Pied de page**, puis **barre d'actions mobile** (`.dock` : « Appeler » + « Demander un
   devis ») visible après le héros et masquée quand le formulaire est à l'écran.

## Charte

- Fond `#F6F7F6`, encre `#15181B`, gris texte `#555B60`, lignes `#D9DDDB`.
- Accent vert sapin `#1E5B4A` (variable `--accent`), jaune chaud `#F2C14E` pour les lumières,
  section sombre `#12161A`.
- Titres : **Fraunces** (serif). Texte et bandeau : **Inter**. Chargées via Google Fonts.
- Pas d'emoji, pas de dégradés décoratifs. Icônes en SVG inline au trait.

## Règles à garder

- Tout en **français**, ton direct et concret, pas de jargon marketing.
- Ne pas inventer de chiffres, d'avis clients ou de réalisations : les manques restent des
  `[PLACEHOLDERS]` visibles.
- Accessibilité : vrais `<button>`/`<a>`/`<label>`, `aria-label` sur les boutons-icônes,
  contraste ≥ 4,5:1, cibles tactiles ≥ 44 px, `prefers-reduced-motion` respecté (règle
  globale dans le `<head>`).
- Responsive testé à 390 px (iPhone) et 1440 px. Aucun débordement horizontal.
- Garder le site léger : pas de framework, pas de bibliothèque d'animation, pas de build.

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
- [ ] Éventuellement : versions néerlandaise et anglaise.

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

1. Modifier `index.html`.
2. Vérifier en local (ouvrir le fichier dans un navigateur, tester 390 px et 1440 px).
3. Commit sur `main`, push : le site se met à jour en ligne en environ une minute.
4. Contrôler sur https://bakarhills.be (en navigation privée, ou en 4G/5G si un cache DNS
   local traîne).
