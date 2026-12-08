# ─── Utilitaires internes ─────────────────────────────────────────────────────


# Demande y/n — retourne 0 si "y", 1 sinon
_ask() {
    local reply
    read -r reply
    [[ "${reply:l}" == "y" ]]
}


# Cherche récursivement vers / le premier dossier contenant $1
# Affiche le chemin trouvé sur stdout, sans changer le répertoire courant
_get_first_of() {
    if [ -e "$1" ]; then
        pwd
        return 0
    fi
    [ "$(pwd)" = "/" ] && return 1
    (cd .. && _get_first_of "$1")
}


# Change de répertoire vers le premier ancêtre contenant $1
find_first_of() {
    local target
    target=$(_get_first_of "$1")

    if [ $? -eq 0 ]; then
        cd "$target" || return 1
    else
        print_status error "Aucun '$1' trouvé."
        return 1
    fi
}
