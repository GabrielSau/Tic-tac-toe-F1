# Tic-Tac-Toe F1

Un jeu de **Morpion** basé sur les données de la Formule 1 (1950–2025).  
Le principe : chaque case de la grille 3×3 correspond à l'intersection de deux critères F1 (écurie, nationalité, circuit, décennie…). Il faut trouver un pilote qui satisfait **les deux critères** simultanément.

---

## Description

Le jeu propose une grille générée aléatoirement à chaque partie. Les lignes et les colonnes représentent des catégories F1 (ex. *"A roulé pour Ferrari"*, *"A gagné à Monaco"*, *"Champion du Monde"*, *"Actif dans les années 2000s"*…). Les deux joueurs s'affrontent en tour par tour : chacun choisit une case et propose un pilote. Si le pilote est valide, la case est marquée. Le premier à aligner trois cases gagne.

**Public cible :** fans de F1 cherchant un quiz/jeu compétitif à deux.

---

## Fonctionnalités

### Core
- Grille 3×3 générée aléatoirement à partir d'une base de données F1 complète (1950–2025)
- 6 types de catégories : écurie, nationalité, circuit gagné, champion du monde, décennie d'activité, vainqueur d'au moins un GP
- Vérification instantanée de la validité d'un pilote pour une case
- Système de victoire/match nul avec détection automatique
- Multi-round : les scores sont conservés entre les manches

### Interface
- Interface graphique **Kivy** (mobile-friendly, compatible Android/iOS)
- API REST **FastAPI** pour la gestion des parties (multijoueur réseau)
- Recherche de pilote par nom en temps réel

### Données
- Ingestion automatique via **FastF1** et **Ergast API**
- Génération des cartes de circuit (tracés GPS réels)
- Base SQLite locale (`f1_grid.db`) avec pilotes, écuries, victoires et championnats

---

## Structure du projet

```
.
├── start_app.py          # Point d'entrée principal (Kivy)
├── api.py                # API REST FastAPI (multijoueur)
├── Procfile              # Déploiement serveur
├── requirements.txt      # Dépendances Python
├── src/
│   ├── database.py       # Modèles SQLAlchemy (Driver, Team, Win)
│   ├── logic.py          # Génération de grille & vérification des réponses
│   ├── ingestion.py      # Import des données F1 (FastF1 + Ergast)
│   └── ui_kivy.py        # Interface graphique Kivy
├── data/
│   └── f1_grid.db        # Base de données SQLite (fournie)
└── img/
    └── circuits/         # Tracés des circuits (générés automatiquement)
```

---

## Installation

### Prérequis
- Python 3.12+
- pip

### Étapes

```bash
# 1. Cloner le dépôt
git clone <URL_DU_REPO>
cd Tic-tac-toe-F1

# 2. Créer et activer un environnement virtuel
python -m venv env
# Windows
.\env\Scripts\Activate.ps1
# macOS / Linux
source env/bin/activate

# 3. Installer les dépendances
pip install -r requirements.txt
```

---

## Lancer le jeu

### Interface graphique (Kivy)

```bash
python start_app.py
```

---

## Comment jouer

1. **Lancer** l'application via `start_app.py`
2. **Lire la grille** : les étiquettes en ligne et en colonne indiquent les critères F1
3. **Cliquer sur une case** pour la sélectionner
4. **Taper le nom d'un pilote** dans la barre de recherche
5. **Valider** en cliquant sur le pilote dans la liste de suggestions
6. Correct → la case vous est attribuée ; Incorrect → c'est au tour de l'adversaire
7. Le premier joueur à aligner **3 cases** gagne la manche

---

## API REST — Endpoints principaux

| Méthode | Route | Description |
|---------|-------|-------------|
| `POST` | `/game/create` | Créer une nouvelle partie |
| `POST` | `/game/join` | Rejoindre une partie existante |
| `GET` | `/game/{id}/state` | Récupérer l'état de la partie |
| `POST` | `/game/play` | Jouer un coup |
| `POST` | `/game/{id}/new_round` | Lancer une nouvelle manche |

---

## Base de données

La base `f1_grid.db` (SQLite) est fournie et pré-remplie avec les données 1950–2025. Si vous souhaitez la régénérer :

```bash
# Initialiser les tables
python -c "from database import init_db; init_db()"

# Importer les données (long, ~1h pour toute la période)
python -c "
from database import init_db
from ingestion import ingest_f1_data, apply_champions
init_db()
ingest_f1_data(1950, 2025)
apply_champions()
"
```

> L'ingestion complète nécessite une connexion internet et peut prendre du temps.  
> Pour tester rapidement, restreindre à quelques saisons récentes : `ingest_f1_data(2020, 2025)`.

---

## Choix techniques

| Composant | Technologie | Justification |
|-----------|------------|---------------|
| Base de données | SQLite + SQLAlchemy | Légère, sans serveur, ORM puissant |
| Interface graphique | Kivy | Multi-plateforme (desktop + mobile) |
| API | FastAPI | Rapide, typage Pydantic, doc auto |
| Données F1 | FastF1 + Ergast | Sources officielles, riches en données |
| Tracés circuits | matplotlib + coordonnées GPS | Tracés fidèles à partir de la télémétrie |

---

## Limites connues et axes d'amélioration

- Les tracés de circuit ne sont disponibles que pour les saisons ≥ 2019 (limite FastF1)
- Le multijoueur réseau repose sur un stockage en mémoire (pas de persistance si le serveur redémarre)
- Pas d'interface de sélection de saison pour l'utilisateur
- Pistes d'amélioration : ajout d'un mode solo contre l'IA, classement en ligne, support Android via Buildozer
- Ajout de nouvelle categorie (exemple: a eu comme team Principal ...)

---

## Usage de l'IA

Le projet a était realiser massivement avec IA sur de nombreuses parties.
Les IAs qui ont etait utilisé:

1. Claude
2. ChatGPT
3. Gemini

---

## Dépendances principales

```
fastapi, uvicorn      # API REST
SQLAlchemy            # ORM base de données
fastf1                # Données F1 (sessions, résultats, télémétrie)
matplotlib, numpy     # Génération des tracés de circuit
kivy                  # Interface graphique
unidecode             # Normalisation des noms de circuits
```

---

## Licence

Données F1 via [FastF1](https://github.com/theOehrly/Fast-F1) — © leurs auteurs respectifs.
