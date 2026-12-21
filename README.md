# Kim-J 🚗

**Kim-J** est l'application de suivi des jours travaillés et des kilomètres professionnels de TRÉMA (TRÉsorerie & MAnagement).

Application web autonome (fichier HTML unique), sans compte, sans base de données et sans collecte de données : tout reste sur l'appareil de l'utilisateur.

🌐 **Accès** : <https://outils.leitrema.fr> (redirection automatique depuis `leitremaconseil-debug.github.io/kim-j/`)

---

## Fonctionnalités

- **Suivi des jours travaillés** : calendrier mensuel tactile, un appui = un jour travaillé
- **Kilomètres professionnels** : saisie des trajets, cumul annuel
- **Cabinets** : affectation d'un jour à un cabinet, avec code couleur (7 maximum)
- **Forfait blanchisserie** : calcul du forfait linge professionnel (abattement de 30 % conformément au tarif net de référence), avec règles officielles BOFiP
- **Relevé compteur** : relevés annuels du compteur véhicule (1er janvier / 31 décembre)
- **Récapitulatif annuel** : synthèse des jours, kilomètres et forfaits
- **Export / Import** : sauvegarde et restauration des données par fichier JSON (changement d'appareil)

## Installation (1 minute)

<p align="center"><img src="qr.svg" alt="QR code vers Kim-J" width="180"/></p>

<p align="center"><b>https://outils.leitrema.fr</b></p>


Sur smartphone, ouvrez le lien dans Chrome ou Safari puis « Ajouter à l'écran d'accueil ». L'application fonctionne ensuite hors connexion (service worker).

## Confidentialité

- Aucune donnée n'est envoyée sur internet : les saisies sont stockées uniquement dans le stockage local du navigateur de l'appareil.
- Aucun compte, aucun traceur, aucune publicité.
- L'export de données génère un fichier que l'utilisateur conserve seul.

## Contenu du dépôt

| Fichier | Rôle |
| --- | --- |
| `index.html` | Application complète (structure, styles, logique) |
| `sw.js` | Service worker (mode hors ligne, gestion du cache) |
| `manifest.webmanifest` | Manifeste d'installation (écran d'accueil) |
| `icon.svg` / `icon-maskable.svg` | Icônes de l'application |
| `logo.b64` | Logo encodé en base 64 |
| `qr.py` | Génération du QR code de l'application |
| `qr.svg` | QR code vers https://outils.leitrema.fr, affiché dans ce README |

## Déploiement

Le site est publié via **GitHub Pages**. Pour publier une mise à jour :

1. Modifier `index.html` (et si nécessaire `sw.js`) ;
2. Incrémenter la version du cache dans `sw.js` (ex. `suivi-jours-km-v14` → `v15`) afin que les installations existantes reçoivent la mise à jour automatiquement ;
3. Déposer les fichiers (« Add file », « Upload files », « Commit changes »).

La mise à jour parvient aux utilisateurs installés : première ouverture = téléchargement en arrière-plan, ouverture suivante = nouvelle version. Aucune donnée n'est perdue.

## Journal des versions

- **v15** (21/12/2026) : bouton « Partager l'application » dans le panneau Paramétrage ; QR code (SVG statique, sans bibliothèque) pointant vers https://outils.leitrema.fr pour transmettre l'application d'un téléphone à l'autre.
- **v16** (21/12/2026) : v16 abandonnée — le bouton 📲 ajouté dans l'en-tête dégradait l'affichage ; retour à la v15, le partage reste accessible depuis le panneau Paramétrage.
- **v18** (21/12/2026) : défilement des panneaux — hauteur maximale à 92 vh et défilement vertical activé sur toutes les feuilles (Paramétrage notamment) ; correctif suite à signalement de Luc.

- **v14** (21/12/2026) : boutons « Exporter mes données » / « Importer une sauvegarde » dans le panneau Paramétrage (sauvegarde JSON pour changement d'appareil) ; note réglementaire du forfait blanchissage dans le récapitulatif annuel ; libellés « Cabinets ».
- **v13 et antérieures** : service worker, forfait blanchisserie, cabinets, relevé compteur, mode hors ligne.

---

© TRÉMA — TRÉsorerie & MAnagement · Document d'information générale · ORIAS 26010375
