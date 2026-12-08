maketarget() {
    local target
    if target=$(_get_first_of Makefile); then
        make -s -C "$target" "$1"
    else
        return 1
    fi
}

# Mise à jour de tous les alias qui l'appellent
alias re="maketarget re"
alias fclean="maketarget fclean"
alias dev="maketarget dev"
alias prod="maketarget prod"


place() {
    case "$1" in
        --help|-h)
            echo "Usage:"
            echo "  place [dossier]       — espace disque + du du dossier"
            return 0
            ;;
    esac

    df -h "$HOME" | tail -n 1
    echo ""
    du -h "$HOME/$1" --max-depth=1 2>/dev/null | sort -hr | head -n 15
}

treecat() {
    local target="${1:-.}"
    local output="${2:-out.txt}"
    
    # Supprime l'ancien fichier de sortie s'il existe pour éviter d'écrire à la suite
    rm -f "$output"
    
    tree "$target" --gitignore -if -a -I "node_modules|package-lock.json|.git" | while read -r file; do
        if [ -f "$file" ]; then
            printf "\n\n--- FILE: %s ---\n" "$file" >> "$output"
            cat "$file" >> "$output"
        fi
    done
    
    print_status success "Résultat écrit dans '$output'."
}
