# LATITUDE · Scripts

[EN](README.md) · **FR**

[← README](../README.fr.md) · [Crédits et licences des RAW](SOURCES.fr.md)

## Dépendances

- RapidRAW avec la commande `export`
- Python 3.11 ou plus récent
- Pillow 10 ou plus récent
- Bash
- curl
- sha256sum
- Police DejaVu Sans

## Premier essai

Depuis la racine du dépôt, installez [Pillow](requirements.txt) si nécessaire, puis lancez le téléchargement et la comparaison.

```bash
python3 -m pip install -r tools/requirements.txt
bash tools/telecharger_raw_validation.sh
python3 tools/comparateur.py --preset Ash --preset Dusk
```

Ouvrez `sortie/index.fr.html` dans votre navigateur. Sans filtre, le comparateur génère 732 JPEG. Les scripts réutilisent les rendus de `sortie/cache/`.

## Scripts

| Fonction | Commande | Résultat par défaut |
|---|---|---|
| Télécharger les RAW | `bash tools/telecharger_raw_validation.sh` | 12 RAW dans `raw/` |
| Comparer les rendus | `python3 tools/comparateur.py` | `sortie/index.fr.html` et `sortie/cache/` |
| Créer les planches | `python3 tools/planches.py` | 44 JPEG dans `sortie/planches/` |
| Illustrer le README | `python3 tools/previews.py` | 8 JPEG par langue dans `Previews/` |
| Générer les galeries | `python3 tools/familles.py` | 8 pages par langue et leurs images dans `Previews/` |

## Options

| Argument | Scripts | Effet |
|---|---|---|
| `--raw "/chemin/vers/raw"` | Tous | Dossier contenant `paysage/` et `portrait/`. Par défaut, `raw/`. |
| `--sortie "sortie/test"` | Python | Dossier de travail et de cache. Les aperçus et galeries restent dans `Previews/`. |
| `--rapidraw "/usr/bin/RapidRAW"` | Python | Chemin de l’exécutable. Par défaut, `RapidRAW` dans le `PATH`. |
| `--famille "Dark Atmosphere"` | Comparateur, planches, galeries | Sélectionner une famille. |
| `--preset "Ash"` | Comparateur, planches | Sélectionner un preset. |
| `--lang fr` | Planches | Légendes en français. Par défaut, `en`. |
| `--help` | Python | Afficher les options. |

Les options `--output` et `--family` correspondent à `--sortie` et `--famille`. Vous pouvez combiner et répéter `--famille` et `--preset`.

```bash
python3 tools/planches.py --famille Landscape --preset Classic --lang fr
python3 tools/familles.py --famille "Portrait B&W"
```
