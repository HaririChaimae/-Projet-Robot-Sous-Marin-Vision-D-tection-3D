# 🤖 Projet Robot Sous-Marin — Vision & Détection 3D

Système de vision par ordinateur pour robot sous-marin : fusion caméra / sonar, détection de cibles (poissons, dauphins) et visualisation 3D en temps réel.

---

## 📸 Aperçu du projet

### Visualisation 3D des cibles (animation)

![Visualisation 3D des poissons — animation](fish_3d_output.gif)

*Animation 3D générée à partir des coordonnées détectées (caméra + sonar).*

---

### Modèle 3D — Dauphin

![Modèle 3D dauphin](dolphin/10014_dolphin_v1_Diffuse.jpg)

*Modèle 3D (OBJ/MTL) utilisé dans la scène sous-marine interactive.*

---

### Architecture du système

![Architecture du système robot sous-marin](images/architecture.png)

*Flux : Robot (caméra + sonar) → Traitement vidéo → Détection → Données 3D → Visualisation.*

---

### Galerie — Images du projet

![Image projet robot sous-marin 1](WhatsApp%20Image%202026-02-04%20at%2023.32.18.jpeg)

![Image projet robot sous-marin 2](WhatsApp%20Image%202026-02-04%20at%2023.32.18(1).jpeg)

![Image projet robot sous-marin 3](WhatsApp%20Image%202026-02-04%20at%2023.32.18(2).jpeg)

---

## 🎯 Objectifs

- **Acquisition** : flux caméra et sonar issus du robot sous-marin
- **Traitement** : prétraitement (flou, seuillage, soustraction de fond)
- **Détection** : repérage des cibles (poissons, etc.) et estimation de position 3D
- **Visualisation** : scène 3D interactive (Three.js) avec flux caméra/sonar et modèles 3D

---

## 📁 Structure du projet

```
Computer Vision/
├── README.md                 # Ce fichier
├── images/                   # Schémas et captures d'écran
│   └── architecture.png      # Schéma d’architecture
├── dolphin/                  # Modèle 3D dauphin (OBJ, MTL, texture)
├── fish_3d_view.html        # Visualisation 3D interactive (navigateur)
├── fish_3d_output.gif       # Animation 3D (sortie visualize_3d.py)
├── visualize_3d.py          # Génération animation 3D (Matplotlib)
├── test360.py               # Pipeline détection (caméra + sonar → JSON)
├── convert_videos.py        # Conversion MP4 → WebM pour le navigateur
├── run_server.bat           # Serveur HTTP local pour fish_3d_view.html
├── camera_fixed.webm        # Flux caméra (pour le navigateur)
├── radar_fixed.webm         # Flux sonar (pour le navigateur)
├── many_fish_coords.json    # Coordonnées 3D des cibles par frame
└── f ish_coords.json        # Autre jeu de coordonnées (sortie test360)
```

---

## 🚀 Démarrage rapide

### Prérequis

- **Python 3** avec : `opencv-python`, `numpy`, `matplotlib`
- Navigateur web récent (Chrome, Firefox, Edge) pour la vue 3D

### 1. Lancer la visualisation 3D dans le navigateur

1. Convertir les vidéos en WebM (si besoin) :
   ```bash
   python convert_videos.py
   ```
2. Démarrer le serveur local :
   ```bash
   run_server.bat
   ```
   ou :
   ```bash
   python -m http.server 8000
   ```
3. Ouvrir : **http://localhost:8000/fish_3d_view.html**

### 2. Contrôles de la vue 3D

| Action        | Contrôle              |
|---------------|------------------------|
| Tourner       | Clic gauche + glisser  |
| Déplacer      | Clic droit + glisser   |
| Zoom          | Molette                |
| Déplacement   | Touches **W A S D**    |
| Monter/Descendre | **Q** / **E**     |
| Verrouiller la caméra | Touche **L**   |

### 3. Régénérer l’animation 3D (GIF)

```bash
python visualize_3d.py
```

Utilise par défaut `fish_coords.json`. Pour un autre fichier, adapter la variable `JSON_FILE` dans le script.

### 4. Lancer le pipeline de détection (caméra + sonar)

Configurer dans `test360.py` les chemins des vidéos (`sonar.flv`, `camera.flv`) et lancer :

```bash
python test360.py
```

Cela produit les vidéos de sortie et le fichier JSON des coordonnées.

---

## 📷 Captures d’écran (à ajouter)

Vous pouvez ajouter dans le dossier **`images/`** des captures de :

- L’interface **fish_3d_view.html** (vue 3D + flux caméra/sonar)
- Exemples de détection sur une frame caméra ou sonar
- Robot ou schéma de déploiement

Exemple d’affichage dans ce README :

```markdown
![Vue 3D dans le navigateur](images/screenshot_3d_view.png)
```

---

## 🔧 Fichiers de données

- **many_fish_coords.json** : coordonnées 3D par frame pour plusieurs cibles (id, x, y, z, dimensions, yaw, confidence).
- **f ish_coords.json** : sortie alternative de `test360.py` (coordonnées par frame).

---

## 📜 Licence & contexte

Projet de **vision par ordinateur** pour robot sous-marin (détection et visualisation 3D).  
Pour toute question ou contribution, ouvrir une issue ou contacter l’équipe du projet.
