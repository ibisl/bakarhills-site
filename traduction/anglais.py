"""Fabrique la version anglaise du site, en/index.html, à partir de index.html (français).

    python traduction/anglais.py

À relancer après chaque modification de index.html : ne jamais modifier en/index.html à la main.
Le script s'arrête et n'écrit rien si un texte français n'a pas de traduction ci-dessous.
Les valeurs envoyées par le formulaire (value, data-service) restent en français : c'est l'entreprise
qui les lit. Dossier bloqué par .htaccess, jamais servi.
"""
import re
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent

# Textes affichés (entre deux balises) et attributs lus par les visiteurs
TEXTES = {
    "Bakar Hills · Rénovation, sécurité et maison connectée": "Bakar Hills · Renovation, security and smart home",
    "Site vitrine d'une page pour Bakar Hills, entreprise de rénovation : peinture, toiture, châssis et portes, plomberie, électricité, ventilation, caméras et maison connectée. Le visiteur regarde une maison se dessiner et se rénover en animation, essaie des interrupteurs de maison connectée, parcourt les services et prépare une demande de devis. Style éditorial clair, titres en serif, accent vert sapin.":
        "One-page website for Bakar Hills, a renovation company: painting, roofing, windows and doors, plumbing, electrical work, ventilation, cameras and smart home. Visitors watch a house being renovated, try smart home switches, browse the services and prepare a quote request. Light editorial style, serif headings, fir green accent.",
    "Bakar Hills rénove votre logement : peinture, toiture, châssis et portes de garage, plomberie, électricité, ventilation et VMC. Installation de caméras et de maison connectée. Dépannage urgent pour locataires et propriétaires.":
        "Bakar Hills renovates your home: painting, roofing, windows and garage doors, plumbing, electrical work and ventilation. Camera and smart home installation. Urgent repairs for tenants and owners.",
    # En-tête
    "Navigation principale": "Main navigation", "Menu mobile": "Mobile menu", "Ouvrir le menu": "Open menu",
    "Langue": "Language",
    "Services": "Services", "Dépannage": "Urgent repairs", "Maison connectée": "Smart home",
    "Réalisations": "Our work", "Contact": "Contact", "Demander un devis": "Request a quote",
    # Accueil
    "Rénovation · Sécurité · Maison connectée": "Renovation · Security · Smart home",
    "Votre logement rénové, sécurisé, connecté.": "Your home, renovated, secured, connected.",
    "Votre": "Your", "logement": "home", "rénové": "renovated", "sécurisé": "secured",
    "co": "co", "nne": "nne", "cté.": "cted.",
    "Toiture, peinture, châssis, plomberie, électricité, ventilation : Bakar Hills rénove votre logement de A à Z. Et pour votre sécurité comme pour votre confort, nous posons caméras et maison connectée.":
        "Roofing, painting, windows, plumbing, electrical work, ventilation: Bakar Hills renovates your home from top to bottom. And for your security and your comfort, we install cameras and smart home systems.",
    "Voir les services": "See our services",
    "Maison en 3D : d'abord abîmée, elle est rénovée, reçoit une caméra puis se connecte à un téléphone":
        "3D house: run-down at first, it is renovated, fitted with a camera, then connected to a phone",
    "Rénové": "Renovated", "Sécurisé": "Secured", "Connecté": "Connected",
    # Services
    "Peinture": "Painting", "Toiture": "Roofing", "Plomberie": "Plumbing", "Châssis": "Windows",
    "Électricité": "Electrical work", "Caméras": "Cameras", "Ventilation": "Ventilation",
    "Châssis et portes": "Windows and doors", "Ventilation et VMC": "Ventilation",
    "Ce que nous faisons": "What we do",
    "01 · Rénovation": "01 · Renovation", "02 · Techniques et maison connectée": "02 · Technical work and smart home",
    "Intérieur et extérieur, de la préparation des supports aux finitions.": "Indoors and outdoors, from surface preparation to the finishing touches.",
    "Rénovation et réparation de couverture. Hors charpente.": "Roof covering renovation and repair. Structural timberwork not included.",
    "Sanitaires, alimentation en eau et évacuations.": "Bathroom fittings, water supply and drainage.",
    "Fenêtres, châssis, portes d'entrée et portes de garage : pose et remplacement.": "Windows, frames, front doors and garage doors: fitting and replacement.",
    "Tableau, prises, éclairage : installations neuves ou à reprendre.": "Fuse box, sockets, lighting: new installations or upgrades to existing ones.",
    "Pose et configuration de systèmes de vidéosurveillance.": "Installation and setup of CCTV systems.",
    "Éclairage, chauffage et accès pilotés depuis votre téléphone.": "Lighting, heating and access controlled from your phone.",
    "Ventilation mécanique contrôlée : installation et remplacement.": "Mechanical ventilation systems: installation and replacement.",
    # Dépannage
    "Dépannage urgent": "Urgent repairs", "Fuite d'eau": "Water leak", "Évacuation bouchée": "Blocked drain",
    "Panne électrique": "Electrical fault", "Toit qui fuit": "Leaking roof",
    "Porte ou fenêtre bloquée": "Stuck door or window", "Garage bloqué": "Stuck garage door",
    "Ventilation en panne": "Ventilation breakdown", "Repeindre un dégât": "Damaged paintwork",
    # Démonstration
    "Maison connectée · Démonstration": "Smart home · Demo",
    "Essayez, la maison répond.": "Try it, the house responds.",
    "Choisissez un scénario, un interrupteur, ou touchez la maison : une fenêtre, le garage, la porte. Chez vous, vous ferez la même chose depuis votre téléphone.":
        "Pick a scene, flip a switch, or tap the house: a window, the garage, the door. In your own home, you'll do the same from your phone.",
    "Scénarios": "Scenes", "J'arrive": "Arriving", "Je pars": "Leaving", "Bonne nuit": "Good night",
    "Éclairage": "Lighting", "Éteint": "Off", "Volets": "Shutters", "Fermés": "Closed", "Garage": "Garage",
    "Fermé": "Closed", "Porte": "Door", "Verrouillée": "Locked", "Actives": "On", "Chauffage": "Heating",
    "17°": "17°", "À l'arrêt": "Off",
    "Maison de nuit en 3D qui réagit aux boutons : éclairage, volets, garage, porte, caméras, chauffage et ventilation":
        "3D house at night that responds to the buttons: lighting, shutters, garage, door, cameras, heating and ventilation",
    "Intérieur": "Indoors", "Humidité": "Humidity", "65": "65", "%": "%", "Consommation": "Power use", "0,3": "0.3", "kW": "kW",
    # Réalisations
    "Réalisations récentes": "Recent work",
    "Emplacements d'exemple : vos photos de chantier viendront ici.": "Sample slots: your project photos will go here.",
    "Réalisation précédente": "Previous project", "Réalisation suivante": "Next project",
    "Réalisations, faites défiler horizontalement": "Our work, scroll sideways",
    "Photo à venir": "Photo coming soon", "[Nom du projet]": "[Project name]",
    "[Ville] · [Type de travaux]": "[Town] · [Type of work]",
    # Contact
    "Parlons de vos travaux": "Let's talk about your project",
    "Décrivez ce que vous voulez faire, avec quelques photos si possible. On revient vers vous avec un devis.":
        "Describe what you would like done, with a few photos if possible. We will get back to you with a quote.",
    "Téléphone": "Phone", "[TÉLÉPHONE]": "[PHONE]", "E-mail": "Email", "[EMAIL DE CONTACT]": "[CONTACT EMAIL]",
    "Zone": "Area", "[ZONE D'INTERVENTION]": "[SERVICE AREA]",
    "Votre nom": "Your name", "Téléphone ou e-mail": "Phone or email", "Votre demande": "Your request",
    "Un devis": "A quote", "Un dépannage urgent": "An urgent repair", "Vous êtes (facultatif)": "You are (optional)",
    "Propriétaire": "Owner", "Locataire": "Tenant", "Travaux concernés": "Type of work",
    "Votre projet ou votre problème": "Your project or problem", "Préparer ma demande": "Prepare my request",
    "© 2026 Bakar Hills · [N° TVA]": "© 2026 Bakar Hills · [VAT NO.]",
    "Actions rapides": "Quick actions", "Appeler": "Call",
    "Bakar Hills": "Bakar Hills",
}

# Morceaux de code : (français, anglais), chacun doit exister au moins une fois
CODE = [
    ('<html lang="fr">', '<html lang="en">'),
    ('<div class="lang" role="group" aria-label="Langue"><span aria-current="true">FR</span><a href="en/" hreflang="en" lang="en" aria-label="English">EN</a></div>',
     '<div class="lang" role="group" aria-label="Langue"><a href="../" hreflang="fr" lang="fr" aria-label="Français">FR</a><span aria-current="true">EN</span></div>'),
    ('"img/', '"../img/'), ("'img/", "'../img/"),
    ('content:" Faites glisser."', 'content:" Swipe to browse."'),
    ("'Fermer le menu' : 'Ouvrir le menu'", "'Close menu' : 'Open menu'"),
    ("lights: ['Éteint', 'Allumé'], shut: ['Ouverts', 'Fermés'], garage: ['Fermé', 'Ouvert']",
     "lights: ['Off', 'On'], shut: ['Open', 'Closed'], garage: ['Closed', 'Open']"),
    ("lock: ['Déverrouillée', 'Verrouillée'], cam: ['En veille', 'Actives']",
     "lock: ['Unlocked', 'Locked'], cam: ['Standby', 'On']"),
    (r"vent: ['À l\'arrêt', 'En marche']", "vent: ['Off', 'On']"),
    ("kw.toFixed(1).replace('.', ',')", "kw.toFixed(1)"),
    (".textContent + ' : ' + words", ".textContent + ': ' + words"),
    ("'Scénario « ' + name + ' » lancé'", "'Scene “' + name + '” started'"),
    ("'Il manque votre nom, un moyen de vous joindre ou la description de votre demande.'",
     "'Please add your name, a way to reach you and a description of your request.'"),
    ("'Votre messagerie s’ouvre avec la demande pré-remplie : il reste à l’envoyer.'",
     "'Your email app is opening with the request filled in: you just need to send it.'"),
    ("'Demande prête. L’envoi sera branché sur l’adresse e-mail de Bakar Hills à la mise en ligne.'",
     "'Request ready. Sending will be connected to the Bakar Hills email address at launch.'"),
    # L'entreprise lit le message en français ; elle doit savoir que le client écrit en anglais
    ("var body = 'Demande : '", "var body = 'Langue du client : anglais\\nDemande : '"),
]


def main():
    s = (RACINE / 'index.html').read_text(encoding='utf-8')
    manque = set()
    for fr, en in CODE:
        if fr not in s:
            manque.add('code : ' + fr)
        s = s.replace(fr, en)

    def texte(t):
        cle = t.strip()
        if not re.search(r'[A-Za-zÀ-ÿ0-9]', cle) or cle in ('FR', 'EN'):
            return t
        if cle not in TEXTES:
            manque.add(cle)
            return t
        return t.replace(cle, TEXTES[cle])

    # On ne touche ni aux styles, ni au script, ni aux dessins SVG
    morceaux = re.split(r'(<style>.*?</style>|<script>.*?</script>|<svg.*?</svg>)', s, flags=re.S)
    for i in range(0, len(morceaux), 2):
        m = re.sub(r'(^|>)([^<>]+)(?=<|$)', lambda x: x[1] + texte(x[2]), morceaux[i])
        m = re.sub(r'((?:aria-label|data-t|data-nom)=")([^"]+)"',
                   lambda x: x[0] if x[2] in ('Français', 'English') else x[1] + texte(x[2]) + '"', m)
        m = re.sub(r'(<meta name="(?:description|claude:search)" content=")([^"]+)"', lambda x: x[1] + texte(x[2]) + '"', m)
        morceaux[i] = m
    if manque:
        sys.exit('Rien écrit. Traductions à ajouter dans traduction/anglais.py :\n- ' + '\n- '.join(sorted(manque)))
    sortie = RACINE / 'en' / 'index.html'
    sortie.parent.mkdir(exist_ok=True)
    note = '<!-- Fichier fabriqué par traduction/anglais.py : ne pas modifier à la main -->\n'
    sortie.write_text(''.join(morceaux).replace('<head>\n', '<head>\n' + note, 1), encoding='utf-8', newline='\n')
    print('en/index.html écrit')


if __name__ == '__main__':
    main()
