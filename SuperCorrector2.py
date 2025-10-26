#!/usr/bin/env python3
"""###############################################################################
README – RESTORE_PHOTOS.PY

AUTEUR : GPT-5 (assistant Python) supervisé par Tim Kobler
COMPATIBILITÉ : Windows, macOS, Linux
VERSION : 1.4

OBJECTIF
========
Ce script restaure automatiquement les photos manquantes dans une collection 
organisée en sous-dossiers, en recherchant les fichiers manquants dans les 
dossiers **Trash** et **Unknown**. Les photos sont supposées être numérotées 
séquentiellement (ex : 1.jpg, 2.jpg, 3.jpg, 4.jpg, etc.) et regroupées par 
**multiples de trois** :

    1–3, 4–6, 7–9, 10–12, etc.

Si, par exemple, dans un dossier on trouve `4.jpg` et `6.jpg` mais pas `5.jpg`, 
le script ira chercher `5.jpg` dans Trash ou Unknown et le déplacera dans le 
bon dossier.

NOUVEAUTÉ :
===========
• Option `--superparent` : permet de traiter **tous les sous-dossiers** d’un 
  dossier parent parent (chaque sous-dossier doit contenir ses propres Trash, 
  Unknown, etc.).
• En cas d’erreur dans un dossier, le script affiche l’erreur et demande à 
l’utilisateur s’il souhaite continuer.

INSTALLATION
============
1. Installer **Python 3.8 ou supérieur** depuis https://www.python.org/downloads/.
2. Aucune bibliothèque externe n’est requise.
3. Vous pouvez placer ce script **n’importe où** (par exemple sur le Bureau).
4. Indiquez simplement le chemin complet du dossier parent ou superparent.

Exemple d’arborescence :

    C:\\Users\\Moi\\Documents\\PhotosSuperParent\\
    ├── Événement1\\
    │   ├── Trash\\
    │   ├── Unknown\\
    │   ├── Vacances\\
    │   └── Mariage\\
    └── Événement2\\
        ├── Trash\\
        ├── Unknown\\
        └── Voyage\\

UTILISATION
===========
Sous Windows :
--------------
    python "C:\\Users\\Moi\\Desktop\\restore_photos.py" --parent "C:\\Users\\Moi\\Documents\\PhotosParent"
    python "C:\\Users\\Moi\\Desktop\\restore_photos.py" --superparent "C:\\Users\\Moi\\Documents\\PhotosSuperParent"

Sous macOS / Linux :
--------------------
    python3 ~/Desktop/restore_photos.py --parent ~/Documents/PhotosParent
    python3 ~/Desktop/restore_photos.py --superparent ~/Documents/PhotosSuperParent

Par défaut, le script fait un **dry-run** (aucun déplacement réel). Pour déplacer :

    python restore_photos.py --parent ... --execute

OPTIONS
=======
--parent / -p       : Dossier parent contenant Trash, Unknown et les sous-dossiers
--superparent / -sp : Dossier contenant plusieurs dossiers parents
--extensions / -e   : Extensions d'image à considérer (.jpg, .jpeg, .png par défaut)
--execute           : Exécuter réellement les déplacements (sinon dry-run)
--min-number        : Ignorer les fichiers dont le numéro est inférieur à cette valeur

###############################################################################
"""

import argparse
import os
import re
import shutil
from collections import Counter, defaultdict

NUMBER_RE = re.compile(r"(\d+)(?=\.[^.]+$)")

def extract_number_and_prefix(filename):
    m = NUMBER_RE.search(filename)
    if not m:
        return None, None
    return int(m.group(1)), filename[:m.start(1)]

def list_images_in_dir(dirpath, extensions):
    try:
        files = []
        for f in os.listdir(dirpath):
            path = os.path.join(dirpath, f)
            if os.path.isfile(path) and os.path.splitext(f)[1].lower() in extensions:
                files.append(f)
        return files
    except FileNotFoundError:
        return []

def find_files_in_sources(sources, number, extensions):
    matches = []
    for src in sources:
        if not os.path.isdir(src):
            continue
        for root, _, files in os.walk(src):
            for f in files:
                if os.path.splitext(f)[1].lower() not in extensions:
                    continue
                num, _ = extract_number_and_prefix(f)
                if num == number:
                    matches.append(os.path.join(root, f))
    return matches

def choose_best_candidate(candidates, target_prefix=None):
    if not candidates:
        return None
    if not target_prefix:
        return candidates[0]
    for c in candidates:
        fname = os.path.basename(c)
        _, prefix = extract_number_and_prefix(fname)
        if prefix and (prefix.startswith(target_prefix) or target_prefix.startswith(prefix)):
            return c
    return candidates[0]

def process_folder(folder_path, sources, extensions, dry_run=True, min_number=1):
    actions = []
    image_files = list_images_in_dir(folder_path, extensions)
    numbers, prefix_counter = [], Counter()

    for f in image_files:
        num, prefix = extract_number_and_prefix(f)
        if num is None or num < min_number:
            continue
        numbers.append(num)
        if prefix:
            prefix_counter[prefix] += 1

    if not numbers:
        return actions

    max_num = max(numbers)
    present = set(numbers)
    target_prefix = prefix_counter.most_common(1)[0][0] if prefix_counter else None

    group_start = 1
    while group_start <= max_num:
        group = range(group_start, group_start + 3)
        present_in_group = [n for n in group if n in present]
        missing_in_group = [n for n in group if n not in present and n >= min_number]

        if present_in_group and missing_in_group:
            for missing in missing_in_group:
                candidates = find_files_in_sources(sources, missing, extensions)
                chosen = choose_best_candidate(candidates, target_prefix)
                if chosen:
                    dest_name = os.path.basename(chosen)
                    dest_path = os.path.join(folder_path, dest_name)
                    actions.append((chosen, dest_path))
                    if not dry_run:
                        try:
                            shutil.move(chosen, dest_path)
                        except Exception as e:
                            actions.append(('ERROR', str(e), chosen, dest_path))
        group_start += 3

    return actions

def walk_and_restore(parent_dir, extensions, dry_run=True, min_number=1):
    parent_dir = os.path.abspath(parent_dir)
    trash_dir = os.path.join(parent_dir, '3_Trash')
    unknown_dir = os.path.join(parent_dir, '4_Unknown')

    sources = []
    for s in [trash_dir, unknown_dir]:
        if os.path.isdir(s):
            sources.append(s)
        else:
            answer = input(f"⚠️  Le dossier '{s}' n'existe pas. Continuer sans lui ? (o/n) ").strip().lower()
            if answer != 'o':
                print("Opération annulée.")
                return {}

    all_actions = defaultdict(list)
    for dirpath, dirnames, filenames in os.walk(parent_dir):
        if any(os.path.abspath(dirpath) == os.path.abspath(s) for s in sources):
            continue
        try:
            actions = process_folder(dirpath, sources, extensions, dry_run, min_number)
            if actions:
                all_actions[dirpath].extend(actions)
        except Exception as e:
            print(f"❌ Erreur dans le dossier {dirpath}: {e}")
            cont = input("Voulez-vous continuer avec les autres dossiers ? (o/n) ").strip().lower()
            if cont != 'o':
                print("Opération interrompue.")
                return all_actions
    return all_actions

def handle_superparent(superparent_dir, extensions, dry_run=True, min_number=1):
    superparent_dir = os.path.abspath(superparent_dir)
    print(f"\n=== Mode superparent activé ===\nDossier : {superparent_dir}\n")

    subfolders = [os.path.join(superparent_dir, d) for d in os.listdir(superparent_dir)
                  if os.path.isdir(os.path.join(superparent_dir, d))]

    for sub in subfolders:
        print(f"\n=== Traitement du dossier parent : {sub} ===")
        try:
            actions = walk_and_restore(sub, extensions, dry_run, min_number)
            if not actions:
                print('Aucune action détectée.')
                return
            total = 0
            for folder, acts in actions.items():
                print(f'\nDans le dossier : {folder}')
                for a in acts:
                    if a and a[0] == 'ERROR':
                        print('  ERREUR de déplacement :', a[2], '->', a[3], ':', a[1])
                        continue
                    src, dst = a
                    total += 1
                    print(f'  {src}  ->  {dst}')

            print('\n---')
            print(f'Nombre total de fichiers déplacés : {total}')
            
        except Exception as e:
            print(f"❌ Erreur lors du traitement de {sub}: {e}")
            cont = input("Voulez-vous continuer avec les autres sous-dossiers ? (o/n) ").strip().lower()
            if cont != 'o':
                print("Arrêt demandé par l'utilisateur.")
                break

def main():
    p = argparse.ArgumentParser(description="Restaurer des photos manquantes depuis Trash/Unknown détectés automatiquement par groupes de 3.")
    group = p.add_mutually_exclusive_group(required=True)
    group.add_argument('--parent', '-p', help='Chemin du dossier parent contenant Trash, Unknown et les sous-dossiers de photos')
    group.add_argument('--superparent', '-sp', help='Dossier contenant plusieurs dossiers parents')
    p.add_argument('--extensions', '-e', nargs='+', default=['.jpg', '.jpeg', '.png'], help='Extensions d\'image à considérer')
    p.add_argument('--execute', action='store_true', help='Effectue réellement les déplacements (par défaut dry-run)')
    p.add_argument('--min-number', type=int, default=1, help='Ignorer les nombres inférieurs à cette valeur')
    args = p.parse_args()

    ext_set = set(e.lower() if e.startswith('.') else f'.{e.lower()}' for e in args.extensions)
    dry_run = not args.execute

    if args.parent:
        print('Dossier parent :', os.path.abspath(args.parent))
        print('Extensions :', ', '.join(sorted(ext_set)))
        print('Mode :', 'EXECUTION RÉELLE' if args.execute else 'DRY-RUN (aucun déplacement effectué)')
        print('---')
        actions = walk_and_restore(args.parent, ext_set, dry_run, args.min_number)
        if not actions:
            print('Aucune action détectée.')
            return
        total = 0
        for folder, acts in actions.items():
            print(f'\nDans le dossier : {folder}')
            for a in acts:
                if a and a[0] == 'ERROR':
                    print('  ERREUR de déplacement :', a[2], '->', a[3], ':', a[1])
                    continue
                src, dst = a
                total += 1
                print(f'  {src}  ->  {dst}')

        print('\n---')
        print(f'Nombre total de fichiers déplacés : {total}')

    if args.superparent:
        print('Dossier superparent :', os.path.abspath(args.superparent))
        print('Extensions :', ', '.join(sorted(ext_set)))
        print('Mode :', 'EXECUTION RÉELLE' if args.execute else 'DRY-RUN (aucun déplacement effectué)')
        print('---')
        handle_superparent(args.superparent, ext_set, dry_run, args.min_number)


if __name__ == '__main__':
    main()
