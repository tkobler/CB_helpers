"""
===========================================================================

🔧 DESCRIPTION
---------------
Ce script permet de trier manuellement des photos à l’aide du clavier.
Il affiche les images une par une et te permet de les déplacer vers des
dossiers et sous-dossiers selon les touches que tu presses.

Au lancement, le script demande le chemin du dossier contenant les images.
Les images seront triées automatiquement dans des sous-dossiers créés à l'intérieur de ce même dossier :
    📂 <votre_dossier>/<Dossier>/<Sous-dossier>/

Exemple :
    - Tu appuies sur la touche "D", puis "1"
      → l’image sera déplacée vers "<votre_dossier>/Glis_glis/around/"
    - Tu appuies sur "T"
      → l’image ira dans "<votre_dossier>/3_Trash/" (sans sous-dossier)
    - Tu appuies sur "U"
      → l’image ira dans "<votre_dossier>/4_Unknown/" (sans sous-dossier)

Nouvelles features :
- Navigation avec flèches gauche/droite pour passer à la photo précédente/suivante sans la trier.
- Après un tri ou undo, la liste des fichiers restants est mise à jour.
- Une fenêtre d'aide mémoire avec les raccourcis clavier est affichée.

---

🧩 INSTALLATION
----------------
1️⃣ Installe Python (version 3.8 ou plus récente).
2️⃣ Installe les bibliothèques nécessaires :
    pip install opencv-python numpy
3️⃣ Place ce script (`script.py`) dans un dossier.

---

▶️ UTILISATION
---------------
Depuis le terminal ou l’invite de commandes :

Sous **Windows** :
    python script.py

Sous **macOS / Linux** :
    python3 script.py

Le programme demande d'abord le chemin du dossier contenant les images.
Ensuite, il ouvre une fenêtre plein écran (ou grande fenêtre)
et affiche les images une à une, ainsi qu'une fenêtre d'aide avec les raccourcis.

---

⌨️ COMMANDES CLAVIER
---------------------
Pendant que tu regardes une image :
    - **Flèche gauche** → photo précédente
    - **Flèche droite** → photo suivante
    - **T** → 3_Trash (sans sous-dossier)
    - **U** → 4_Unknown (sans sous-dossier)
    - **S** → Domestic_goats_Domestic_sheep puis 1 (around) ou 2 (inside)
    - **D** → Glis_glis puis 1 (around) ou 2 (inside)
    - **H** → Lepus_timidus puis 1 (around) ou 2 (inside)
    - **L** → Lynx_lynx puis 1 (around) ou 2 (inside)
    - **M** → Marmota_marmota puis 1 (around) ou 2 (inside)
    - **F** → Martes_foina puis 1 (around) ou 2 (inside)
    - **W** → Mustela_spp puis 1 (around) ou 2 (inside)
    - **C** → Rupicapra_rupicapra puis 1 (around) ou 2 (inside)
    - **X** → Unk_mammal puis 1 (around) ou 2 (inside)
    - **R** → Unk_rodent puis 1 (around) ou 2 (inside)
    - **V** → Vulpes_vulpes puis 1 (around) ou 2 (inside)
    - **I** → Capra_ibex puis 1 (around) ou 2 (inside)
    - **A** → Alectoris_graeca puis 1 (around) ou 2 (inside)
    - **P** → Lagopus_muta puis 1 (around) ou 2 (inside)
    - **B** → Lyrurus_tetrix puis 1 (around) ou 2 (inside)
    - **N** → Nucifraga_caryocatactes puis 1 (around) ou 2 (inside)
    - **K** → Phoenicurus_ochruros puis 1 (around) ou 2 (inside)
    - **O** → Turdus_torquatus puis 1 (around) ou 2 (inside)
    - **E** → Turdus_viscivorus puis 1 (around) ou 2 (inside)
    - **Y** → Unk_bird puis 1 (around) ou 2 (inside)
    - **Z** → annuler le dernier déplacement (Undo), et sauter à l'image annulée
    - **Q** ou **Échap (Esc)** → quitter proprement le programme
    - **C** → annuler la sélection en cours (si tu veux changer de catégorie)

Les dossiers de destination sont créés automatiquement s’ils n’existent pas.
Note : Si les flèches ne fonctionnent pas, ajoutez print(key) dans la boucle pour voir le code clé et ajustez ARROW_LEFT et ARROW_RIGHT.
Note : Les touches sont insensibles à la casse (majuscule/minuscule).

---

💾 EXEMPLE DE FLUX DE TRAVAIL
------------------------------
Supposons que tu as 10 photos dans ton dossier spécifié.

1. Le programme affiche la 1ʳᵉ photo.
2. Utilise les touches 9 et 0 pour naviguer.
3. Quand prêt, appuie sur :
       D → pour la catégorie "Glis_glis"
       1 → pour le sous-dossier "around"
   → La photo est déplacée vers `<votre_dossier>/Glis_glis/around/`, liste mise à jour.
   Ou appuie sur T → direct vers `<votre_dossier>/3_Trash/`

4. Si tu t’es trompé :
       Z → la dernière image revient dans le dossier principal, et tu sautes à elle.

5. Appuie sur Q ou Échap pour quitter à tout moment.

---

🧠 ASTUCES
-----------
- Si une image ne s’affiche pas, vérifie qu’elle a une extension correcte
  (jpg, png, jpeg, bmp, tiff, gif, webp).
- Clique une fois dans la fenêtre OpenCV pour activer la capture du clavier.
- Sous macOS, la fenêtre plein écran peut être "maximisée" sans cacher le Dock.

---

📁 ORGANISATION FINALE
-----------------------
Après le tri, tu obtiendras une arborescence du type :

<votre_dossier>/
 ├── 3_Trash/
 │    ├── image01.jpg
 ├── 4_Unknown/
 │    └── image02.jpg
 ├── Glis_glis/
 │    ├── around/
 │    │    ├── image03.jpg
 │    └── inside/
 │         └── image04.png
 ├── Domestic_goats_Domestic_sheep/
 │    ├── around/
 │    │    └── image05.jpg
 └── ... (autres catégories)

---

🛑 POUR QUITTER
----------------
Appuie simplement sur la touche **Q** ou **Échap** :
la fenêtre se ferme proprement et les modifications déjà faites sont conservées.

===========================================================================
"""

import os
import sys
import glob
import shutil
import traceback
import cv2
import numpy as np

# ----- Configuration -----
SOURCE_DIR = None  # Sera défini par l'utilisateur
WINDOW_NAME = "Tri manuel (Touches spécifiques + 1/2...) | Z=Annuler | Q/Echap=Quitter"
HELP_WINDOW_NAME = "Raccourcis Clavier (Aide Mémoire)"
ALLOWED_EXTS = ("*.jpg", "*.jpeg", "*.png", "*.bmp", "*.tiff", "*.gif", "*.webp")
ARROW_LEFT = 57  # Code pour flèche gauche sur Windows (ajustez si nécessaire, testez avec print(key))
ARROW_RIGHT = 48  # Code pour flèche droite sur Windows
max_width = 2600 # écran large typique
max_height = 1900 # écran haut typique

# Catégories mappées aux touches (en minuscules)
CATEGORIES = {
    't': '3_Trash',
    'u': '4_Unknown',
    's': 'Domestic_goats_Domestic_sheep ',
    'd': 'Glis_glis (edible doormouse)',
    'h': 'Lepus_timidus (mountain hare)',
    'l': 'Lynx_lynx (eurasian lynx)',
    'm': 'Marmota_marmota (alpine marmot)',
    'f': 'Martes_foina (stone martin)',
    'w': 'Mustela_spp (weasels)',
    'c': 'Rupicapra_rupicapra (chamois)',
    'x': 'Unk_mammal',
    'r': 'Unk_rodent',
    'v': 'Vulpes_vulpes (red fox)',
    'i': 'Capra_ibex (alpine ibex)',
    'a': 'Alectoris_graeca (rock partridge)',
    'p': 'Lagopus_muta (rock ptarmigan)',
    'b': 'Lyrurus_tetrix (black grouse)',
    'n': 'Nucifraga_caryocatactes (nutcracker)',
    'k': 'Phoenicurus_ochruros (black redstat)',
    'o': 'Turdus_torquatus (ring ouzel)',
    'e': 'Turdus_viscivorus (mistle thrush)',
    'y': 'Unk_bird',
}

# Catégories sans sous-dossiers
NO_SUB_CATEGORIES = ['3_Trash', '4_Unknown']

# Sous-dossiers mappés
SUB_FOLDERS = {
    '1': 'around',
    '2': 'inside',
}
# --------------------------

# Récupère la liste des fichiers image dans le dossier source.
def gather_image_files(source_dir):
    files = []
    for ext in ALLOWED_EXTS:
        files.extend(glob.glob(os.path.join(source_dir, ext)))
    return sorted(files)

# Crée le dossier s’il n’existe pas.
def ensure_dir(path):
    os.makedirs(path, exist_ok=True)

# Déplace le fichier src vers dst_dir, évitant les écrasements.
def move_file(src, dst_dir):
    try:
        ensure_dir(dst_dir)
        dst = os.path.join(dst_dir, os.path.basename(src))
        # éviter écrasement
        if os.path.exists(dst):
            base, ext = os.path.splitext(os.path.basename(src))
            i = 1
            while os.path.exists(os.path.join(dst_dir, f"{base}_{i}{ext}")):
                i += 1
            dst = os.path.join(dst_dir, f"{base}_{i}{ext}")
        shutil.move(src, dst)
        return dst
    except Exception:
        print(f"Erreur de déplacement : {src} → {dst_dir}")
        traceback.print_exc()
        return None

# Annule le dernier déplacement (si possible).
def undo_move(last_move):
    """Annule le dernier déplacement (si possible)."""
    if not last_move:
        print("Aucune action à annuler.")
        return None
    src, dst = last_move
    try:
        if os.path.exists(dst):
            ensure_dir(SOURCE_DIR)
            restored = os.path.join(SOURCE_DIR, os.path.basename(dst))
            shutil.move(dst, restored)
            print(f"Annulé : {os.path.basename(dst)} → {SOURCE_DIR}")
            return restored
        else:
            print("Impossible d’annuler (fichier manquant).")
            return None
    except Exception:
        print("Erreur lors de l’annulation :")
        traceback.print_exc()
        return None

# Dessine le texte en overlay sur l’image
def draw_overlay(img, lines, scale=1.0):
    x, y0 = 70, 100
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 2 * scale      # ← augmente la taille du texte
    thickness = 3                 # ← rend le texte plus épais
    line_spacing = 200             # ← espace entre les lignes

    for i, line in enumerate(lines):
        y = y0 + i * int(line_spacing * scale)
        # Ombre noire pour la lisibilité
        cv2.putText(img, line, (x, y), font, font_scale, (0, 0, 0), thickness + 2, cv2.LINE_AA)
        # Texte blanc par-dessus
        cv2.putText(img, line, (x, y), font, font_scale, (255, 255, 255), thickness, cv2.LINE_AA)

# Adapte l’image à la taille de l’écran
def fit_image_to_screen(img):
    h, w = img.shape[:2]
    scale = min(max_width / w, max_height / h, 1.0)
    new_w, new_h = int(w * scale), int(h * scale)
    if scale < 1.0:
        return cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_AREA), scale
    return img, 1.0

# Affiche une fenêtre d'aide avec les raccourcis clavier
def display_help_window():
    # Créer une image vide (fond noir)
    help_img = np.zeros((1600, 1200, 3), np.uint8)  # Hauteur 1200 pour accommoder plus de lignes

    # Paramètres du texte
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 1
    thickness = 2
    line_spacing = 40
    x, y = 20, 30

    # Titre
    cv2.putText(help_img, "Raccourcis Clavier :", (x, y), font, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
    y += 2 * line_spacing

    # Lister les catégories
    for key, category in sorted(CATEGORIES.items(), key=lambda item: item[0]):
        text = f"{key.upper()} : {category}"
        if category not in NO_SUB_CATEGORIES:
            text += " + 1 (around) / 2 (inside)"
        cv2.putText(help_img, text, (x, y), font, font_scale, (255, 255, 255), thickness, cv2.LINE_AA)
        y += line_spacing

    # Ajouter les autres commandes
    y += line_spacing
    cv2.putText(help_img, "Autres commandes :", (x, y), font, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
    y += line_spacing
    other_commands = [
        "9 : Photo precedente",
        "0 : Photo suivante",
        "Z : Annuler (Undo)",
        "C : Annuler selection",
        "Q / Esc : Quitter"
    ]
    for cmd in other_commands:
        cv2.putText(help_img, cmd, (x, y), font, font_scale, (255, 255, 255), thickness, cv2.LINE_AA)
        y += line_spacing

    # Créer la fenêtre et afficher l'image
    cv2.namedWindow(HELP_WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(HELP_WINDOW_NAME, 800, 1200)
    cv2.imshow(HELP_WINDOW_NAME, help_img)

def main():
    global SOURCE_DIR
    SOURCE_DIR = input("Entrez le chemin du dossier contenant les images : ").strip()
    if not os.path.isdir(SOURCE_DIR):
        print(f"Le dossier '{SOURCE_DIR}' n'existe pas.")
        sys.exit(1)

    files = gather_image_files(SOURCE_DIR)
    if not files:
        print(f"Aucune image trouvée dans '{SOURCE_DIR}'.")
        sys.exit(0)

    cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
    cv2.resizeWindow(WINDOW_NAME, 1920, 1080)

    # Afficher la fenêtre d'aide
    display_help_window()

    idx = 0
    last_move = None

    print("=== Tri manuel ===")
    print("Touches spécifiques = catégorie, puis 1/2 pour around/inside si applicable")
    print("Flèches 9/0 = naviguer, Z = annuler le dernier déplacement, Q ou Échap = quitter")
    print("==================")

    while True:
        if not files:
            print("Toutes les images ont été triées !")
            break

        if idx < 0:
            idx = 0
        if idx >= len(files):
            idx = len(files) - 1 if files else 0

        img_path = files[idx]
        if not os.path.exists(img_path):
            files = gather_image_files(SOURCE_DIR)
            continue

        img = cv2.imread(img_path)
        if img is None:
            print(f"Impossible de lire {img_path}, ignoré.")
            files = [f for f in files if f != img_path]
            continue

        display_img, scale = fit_image_to_screen(img)
        filename = os.path.basename(img_path)
        draw_overlay(display_img, [
            f"[{idx+1}/{len(files)}] {filename}"], scale)
        cv2.imshow(WINDOW_NAME, display_img)

        # attendre une touche
        selecting = False
        main_folder = None
        while True:
            key = cv2.waitKey(0)
            print(f"Key pressed: {key}")  # Décommenter pour debugger les codes clés
            if key == -1:
                continue

            if key == 27 or (key == ord('q') or key == ord('Q')):
                print("Quitte proprement.")
                cv2.destroyAllWindows()
                return

            key_char_lower = chr(key & 0xFF).lower() if key < 256 else ''

            if key == ARROW_LEFT:
                if idx > 0:
                    idx -= 1
                break  # recharger l'image précédente

            if key == ARROW_RIGHT:
                idx += 1
                break  # recharger l'image suivante

            if key_char_lower == 'z':
                restored = undo_move(last_move)
                if restored:
                    files.append(restored)
                    files = sorted(files)
                    try:
                        idx = files.index(restored)
                    except ValueError:
                        pass
                    last_move = None
                break  # recharger

            if not selecting and key_char_lower in CATEGORIES:
                main_folder = CATEGORIES[key_char_lower]
                print(f"Catégorie sélectionnée : {main_folder}")
                if main_folder in NO_SUB_CATEGORIES:
                    dest_dir = os.path.join(SOURCE_DIR, main_folder)
                    dst = move_file(img_path, dest_dir)
                    if dst:
                        last_move = (img_path, dst)
                        print(f"→ {dst}")
                        files = [f for f in files if f != img_path]
                        if idx >= len(files):
                            idx = len(files) - 1 if files else -1
                    break  # recharger
                else:
                    selecting = True
                    print("Choisis 1 (around) ou 2 (inside)")
                    continue

            if selecting:
                if key_char_lower == 'c':
                    selecting = False
                    main_folder = None
                    print("Annulation de la sélection.")
                    continue

                if key_char_lower in SUB_FOLDERS:
                    sub_folder = SUB_FOLDERS[key_char_lower]
                    dest_dir = os.path.join(SOURCE_DIR, main_folder, sub_folder)
                    dst = move_file(img_path, dest_dir)
                    if dst:
                        last_move = (img_path, dst)
                        print(f"→ {dst}")
                        files = [f for f in files if f != img_path]
                        if idx >= len(files):
                            idx = len(files) - 1 if files else -1
                    selecting = False
                    main_folder = None
                    break  # recharger la suivante ou ajustée

    cv2.destroyAllWindows()
    print("Tri terminé !")

if __name__ == "__main__":
    main()
