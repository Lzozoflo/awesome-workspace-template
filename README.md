<div align="center">

# 🗂️ Workspace Dotfiles

**Un workspace propre, basé sur des sous-modules Git clonés _à la demande_,**
**piloté par 3 interfaces terminal (TUI) en Python.**

![Python](https://img.shields.io/badge/Python-3.13-3776AB?logo=python&logoColor=white)
![uv](https://img.shields.io/badge/uv-ready-DE5FE9?logo=astral&logoColor=white)
![Textual](https://img.shields.io/badge/TUI-Textual-0EA5E9)
![Shell](https://img.shields.io/badge/shell-zsh%20%7C%20bash-4EAA25?logo=gnubash&logoColor=white)
![Git](https://img.shields.io/badge/Git-submodules-F05032?logo=git&logoColor=white)

</div>

---

## ✨ Pourquoi ce repo ?

Centraliser tous ses projets dans un seul dépôt parent, **sans tout cloner** :
chaque projet est un sous-module que l'on installe ou retire en deux clics.
Plus de `git submodule update --init` à taper de mémoire, tout se pilote depuis le terminal avec des interfaces interactives.

| 🎯 Besoin | 🛠️ Alias | 📄 Script |
| :--- | :---: | :--- |
| Gérer les sous-modules (installer, décloner, switch de branche, ajouter, supprimer) | `gsubmodule` | `bin/gsubmodule.py` |
| Voir ce qui a changé, indexer, commiter avec préfixe, pousser | `gcheck` | `bin/gcheck.py` |
| Ouvrir un ou tous les sous-modules installés dans VS Code | `gcode` | `bin/gcode.py` |

---

## 🚀 Installation

```bash
# 1. Cloner le dépôt (ou « Use this template » sur GitHub)
git clone <url-de-ton-repo> ~/Project
cd ~/Project

# 2. Lancer l'initialisation
chmod +x setup.sh && ./setup.sh

# 3. Recharger le shell
source ~/.zshrc   # ou ~/.bashrc
```

Le script `setup.sh` s'occupe de tout, **sans `sudo`** (tout reste dans le `$HOME`) :

- ✅ installe (ou met à jour) [`uv`](https://docs.astral.sh/uv/)
- ✅ installe [`oh-my-zsh`](https://ohmyz.sh/) s'il est absent
- ✅ configure Git (`submodule.recurse false`, `pull.rebase false`, branche `main` par défaut…)
- ✅ crée le lien symbolique `~/.workspace.sh` → `.dotfiles/alias/.workspace.sh`
- ✅ ajoute automatiquement le `source` dans ton `~/.zshrc` ou `~/.bashrc`

> [!NOTE]
> Les TUI lisent le `.gitmodules` du dossier `~/Project` (constante `ROOT_REPO` dans `bin/utils.py`).
> Si tu clones ailleurs, adapte cette valeur.

---

## 🧰 Les 3 commandes

### 📦 `gsubmodule` : gestion des sous-modules

Une vue en trois colonnes : **Installés ⇄ Branches ⇄ Non installés**.

- `<` installe le sous-module sélectionné (`init` + clone)
- `>` le déclone (`deinit`) pour libérer de la place
- **Switch** change de branche, **Supprimer** retire complètement le sous-module
- La barre du bas permet d'**ajouter** un dépôt (URL + emplacement), même s'il est vide côté remote

| Touche | Action |
| :---: | :--- |
| `r` | Rafraîchir |
| `q` | Quitter |

### ✅ `gcheck` : status, commit & push multi-dépôts

- Liste les sous-modules **modifiés** ou **en avance sur `origin`**
- Sélection des fichiers à indexer avec un **aperçu** à droite
- Commit avec préfixe normalisé : `[fix]` `[feat]` `[refactor]` `[docs]` `[chore]` `[norme]` `[test]`
- Push directement depuis l'interface

| Touche | Action |
| :---: | :--- |
| `a` | Tout sélectionner / désélectionner |
| `r` | Rafraîchir |
| `q` | Quitter |

### 🧑‍💻 `gcode` : lanceur VS Code

Un arbre de tous les sous-modules installés, pour ouvrir le bon projet sans chercher.

| Touche | Action |
| :---: | :--- |
| `o` | Ouvrir le sous-module dans VS Code |
| `a` | Tout ouvrir |
| `r` | Rafraîchir |
| `q` | Quitter |

> [!TIP]
> Les TUI demandent un terminal d'au moins **80×24**. En dessous, elles s'arrêtent avec un message d'erreur clair.

---

## 🗺️ Structure du dépôt

```text
.
├── setup.sh                  # Initialisation : uv, oh-my-zsh, Git, symlink, shell
├── .gitmodules               # Tes sous-modules
├── .gitignore
├── README.md
└── .dotfiles/
    ├── pyproject.toml        # Dépendances (rich, textual) gérées par uv
    ├── .python-version       # Python 3.13
    ├── alias/
    │   ├── .workspace.sh     # Point d'entrée : exports + alias gcode / gcheck / gsubmodule
    │   ├── zsh/              # Alias chargés automatiquement (Git, C, Python, React, 42…)
    │   └── .Markdown/        # Antisèches (conditions zsh…)
    ├── bin/
    │   ├── utils.py          # Helpers partagés (sous-modules, branches, taille du terminal)
    │   ├── gsubmodule.py     # TUI sous-modules
    │   ├── gcheck.py         # TUI commit / push
    │   └── gcode.py          # TUI lanceur VS Code
    ├── snippets/             # Snippets VS Code (liés vers ~/.config/Code/User/snippets)
    └── Blueprint.mb/         # Conventions de nommage et blueprint de projet
```

---

## 🎨 Personnalisation

- **Préfixes de commit** : modifie la liste `PREFIXES` dans `.dotfiles/bin/gcheck.py`
- **Dossier des projets** : change `ROOT_REPO` dans `.dotfiles/bin/utils.py`
- **Nouveaux alias** : ajoute un fichier `.zsh` dans `.dotfiles/alias/zsh/`, il sera sourcé automatiquement
- **Thème zsh** : variable `ZSH_THEME` dans `.dotfiles/alias/zsh_theme.sh`

---

## 🧱 Stack

[Python](https://www.python.org/) · [uv](https://docs.astral.sh/uv/) · [Textual](https://textual.textualize.io/) · [Rich](https://rich.readthedocs.io/) · zsh / bash · Git submodules

<div align="center">

Fait avec ☕ et beaucoup trop de restart complet d'environnement.

</div>