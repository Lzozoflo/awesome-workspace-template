#!/bin/bash
# set -euo pipefail

# ==========================================
# CONFIGURATION UTILISATEUR
REPOSITORY_DOTFILES_PATH="Exemple-dotfiles"
ALIAS_PATH="$REPOSITORY_DOTFILES_PATH/alias/workspace.sh"
LINK_PATH="$HOME/.workspace.sh"
# ==========================================

VERT=$'\e[32m'
JAUNE=$'\e[33m'
ROUGE=$'\e[31m'
RESET=$'\e[0m'

# 1. Vérification, installation ou mise à jour de uv
echo -e "${JAUNE}-> Vérification de uv...${RESET}"
if ! command -v uv >/dev/null 2>&1; then
    echo -e "${JAUNE}uv n'est pas installé. Installation en cours...${RESET}"
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
else
    echo -e "${VERT}uv est déjà installé ($(uv --version)). Vérification des mises à jour...${RESET}"
    uv self update 2>/dev/null || echo -e "${JAUNE}Note : Mise à jour automatique ignorée (déjà à jour ou géré par paquet).${RESET}"
fi



# 2. Configuration Git globale
if [ "$(git config --global submodule.recurse)" != "false" ]; then
    echo -e "\n${JAUNE}-> Configuration Git : Désactivation de la récursion...${RESET}"
    git config --global submodule.recurse false
fi

# 3. Initialisation du sous-module, lien symbolique et source auto
if [ -n "${ALIAS_PATH:-}" ]; then
    echo -e "\n${JAUNE}-> Configuration des alias détectée : $ALIAS_PATH${RESET}"
    SUBMODULE_DIR=$(echo "$ALIAS_PATH" | cut -d'/' -f1)

    if [ -f ".gitmodules" ] && git config --file .gitmodules --get-regexp path | awk '{ print $2 }' | grep -qx "$SUBMODULE_DIR"; then
        echo -e "${JAUNE}Initialisation du sous-module '$SUBMODULE_DIR' uniquement...${RESET}"
        git submodule update --init "$SUBMODULE_DIR"
    fi

    FULL_ALIAS_PATH="$(pwd)/$ALIAS_PATH"
    if [ -f "$FULL_ALIAS_PATH" ]; then
        ln -sfn "$FULL_ALIAS_PATH" "$LINK_PATH"
        echo -e "${VERT}-> Lien symbolique créé : $LINK_PATH -> $FULL_ALIAS_PATH${RESET}"

        SHELL_RC="$HOME/.bashrc"
        [[ "$SHELL" == *"zsh"* ]] && SHELL_RC="$HOME/.zshrc"

        SOURCE_LINE="[ -f \"$LINK_PATH\" ] && source \"$LINK_PATH\""

        if ! grep -Fq "$LINK_PATH" "$SHELL_RC" 2>/dev/null; then
            echo -e "\n$SOURCE_LINE" >> "$SHELL_RC"
            echo -e "${VERT}-> Source auto ajouté à $SHELL_RC !${RESET}"
        else
            echo -e "${VERT}-> Le source auto est déjà présent dans $SHELL_RC.${RESET}"
        fi
    else
        echo -e "${ROUGE}Erreur : Le fichier '$FULL_ALIAS_PATH' est introuvable.${RESET}"
    fi
fi

echo -e "\n${VERT}Initialisation terminée !${RESET}"
