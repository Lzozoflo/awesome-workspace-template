# Workspace Template (Git Submodules + Textual TUI + uv)

Base réutilisable pour centraliser vos projets via des sous-modules Git clonés à la demande, pilotés par deux interfaces terminal (TUI) Python propulsées par `uv` et `Textual`.

## Structure du dépôt

```text
.
├── setup.sh                      # Script d'initialisation (uv, git, symlink, shell)
├── .gitmodules                   # Déclaration de vos sous-modules Git
├── README.md
└── Exemple-dotfiles/
    ├── pyproject.toml            # Dépendances Python gérées par uv (textual, rich)
    ├── alias/
    │   └── workspace.sh          # Export WORKSPACE_ROOT et alias (ur, gcheck, gsub)
    └── bin/
        ├── git_utils.py          # Utilitaires Git et détection dynamique du root
        ├── check_git_tui.py      # TUI de commit/push multi-dépôts
        └── git_submodule.py      # TUI de gestion des sous-modules
```

## Fonctionnalités

* **Clonage à la demande** : désactive `submodule.recurse` globalement pour ne télécharger que les dépôts utiles.
* **Symlink automatique** : `setup.sh` lie `workspace.sh` vers `~/.workspace.sh` et l'ajoute automatiquement à votre `~/.zshrc` ou `~/.bashrc`.
* **`gsub`** : TUI pour installer (`init`), décloner (`deinit`), supprimer, changer de branche ou ajouter un sous-module (gère les dépôts distants vides).
* **`gcheck`** : TUI pour lister les sous-modules modifiés ou en avance sur `origin`, sélectionner les fichiers à indexer, commiter avec préfixe normalisé (`[feat]`, `[fix]`, `[refactor]`, `[docs]`, `[chore]`, `[test]`) et pousser.

## Démarrage rapide

1. **Créer votre dépôt** : cliquez sur **Use this template** sur GitHub, puis clonez votre dépôt en local.
2. **Configurer `setup.sh`** : vérifiez ou adaptez les variables en haut du fichier :
   ```bash
   REPOSITORY_DOTFILES_PATH="Exemple-dotfiles"
   ALIAS_PATH="$REPOSITORY_DOTFILES_PATH/alias/workspace.sh"
   LINK_PATH="$HOME/.workspace.sh"
   ```
3. **Lancer l'initialisation** :
   ```bash
   chmod +x setup.sh && ./setup.sh
   source ~/.zshrc  # ou ~/.bashrc
   ```

## Commandes disponibles

| Alias / Commande | Action |
| :--- | :--- |
| `gsub` | Ouvre la TUI de gestion des sous-modules |
| `gcheck` | Ouvre la TUI de statut, commit et push |
| `ur <fichier.py>` | Raccourci pour `uv run <fichier.py>` |

## Mémo `uv`

| Commande | Action |
| :--- | :--- |
| `uv init` | Crée un `pyproject.toml` dans le projet courant |
| `uv add <pkg>` / `uv remove <pkg>` | Ajoute ou supprime une dépendance |
| `uv sync` | Installe toutes les dépendances depuis `pyproject.toml` |
| `uv run <script.py>` | Exécute un script dans son environnement isolé |

## Personnalisation

* **Préfixes de commit** : modifiez la liste `PREFIXES` dans `Exemple-dotfiles/bin/check_git_tui.py`.
* **Dotfiles privés** : remplacez `Exemple-dotfiles` par votre propre sous-module dans `.gitmodules` et mettez à jour `REPOSITORY_DOTFILES_PATH` dans `setup.sh`.