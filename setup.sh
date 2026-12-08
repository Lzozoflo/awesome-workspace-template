#!/bin/bash
# set -euo pipefail

# ==========================================
# CONFIGURATION UTILISATEUR
DOTFILES_DIR=".dotfiles"
ALIAS_PATH="$DOTFILES_DIR/alias/.workspace.sh"
LINK_PATH="$HOME/.workspace.sh"
# ==========================================

VERT=$'\e[32m'
JAUNE=$'\e[33m'
ROUGE=$'\e[31m'
RESET=$'\e[0m'

echo -e "${JAUNE}-> Vérification de uv...${RESET}"
if ! command -v uv >/dev/null 2>&1; then
    echo -e "${JAUNE}uv n'est pas installé. Installation en cours...${RESET}"
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
else
    echo -e "${VERT}uv est déjà installé ($(uv --version)). Vérification des mises à jour...${RESET}"
    uv self update 2>/dev/null || echo -e "${JAUNE}Note : Mise à jour automatique ignorée (déjà à jour ou géré par paquet).${RESET}"
fi

echo -e "\n${JAUNE}-> Vérification de oh-my-zsh...${RESET}"
if [ -f "$HOME/.oh-my-zsh/oh-my-zsh.sh" ]; then
    echo -e "${VERT}oh-my-zsh est déjà installé.${RESET}"
else
    echo -e "${JAUNE}oh-my-zsh n'est pas installé. Installation en cours...${RESET}"
    if KEEP_ZSHRC=yes RUNZSH=no CHSH=no \
        sh -c "$(curl -fsSL https://raw.githubusercontent.com/ohmyzsh/ohmyzsh/master/tools/install.sh)" "" --unattended; then
        echo -e "${VERT}oh-my-zsh installé.${RESET}"
    else
        echo -e "${ROUGE}Échec de l'installation de oh-my-zsh.${RESET}"
    fi
fi

echo -e "\n${JAUNE}-> Configuration Git...${RESET}"
git config --global user.email "florent.cretin@hotmail.fr"
git config --global user.name  "Lzozoflo"
git config --global pull.rebase false
git config --global submodule.recurse false
git config --global init.defaultBranch main


if [ -n "${ALIAS_PATH:-}" ]; then


    rm $HOME/.config/Code/User/snippets -r
    ln -sf $DOTFILES_PATH/.snippets $HOME/.config/Code/User/snippets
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

# source $LINK_PATH
echo -e "\n${VERT}Initialisation terminée !${RESET}"
echo -e "\n${JAUNE}Do: source $LINK_PATH !${RESET}"