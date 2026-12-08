# ─── Aliases ─────────────────────────────────────────────────────────────────

alias remote='git remote -v'
alias remote_add='git remote add'
alias p='push'
alias psuh='push'   # la faute de frappe 😄

clonegoinfre() {
    git -C /home/fcretin/goinfre clone "$1" vog
    code /home/fcretin/goinfre/vog
}

# ─── Git : état ──────────────────────────────────────────────────────────────

_is_dirty() {
    [[ -n $(git status --porcelain) ]]
}

# ─── Git : push interne ───────────────────────────────────────────────────────

_push() {
    local target="$1"
    local no_status="${2:-}"

    ! _is_dirty && return 0

    # Subshell : le `cd` de find_first_of n'affecte pas le shell parent
    (
        find_first_of .git || exit 1

        if [[ "$no_status" != "--no-status" ]]; then
            print_status info "Vous êtes sûr de vouloir push tout ça ?"
            git status -s
            print_status info "Voulez-vous faire [add / commit / push] ? (y/n) : " -n
            _ask || exit 1
        fi

        local branch
        branch=$(git branch --show-current)


        git add .               || exit 1
        git commit -m "$target" || exit 1
        git push                || exit 1

        print_status success "Push sur '$branch' effectué !"
    )
}


# ─── Git : push interactif ────────────────────────────────────────────────────

push() {
    if [[ -n "$1" ]]; then
        _push "$1"
        return $?
    fi

    if ! _is_dirty; then
        print_status info "Repo propre — rien à pusher."
        return 0
    fi

    print_status info "Modifications détectées."

    find_first_of .git || return 1

    git status -s

    cd $OLDPWD

    print_status info "Voulez-vous faire [add / commit / push] ? (y/n) : " -n

    local choice
    read -r choice
    echo ""

    case "${choice:l}" in
        y)
            print_status info "Message de commit : " -n
            read -r choice
            _push "$choice" "--no-status"
            ;;
    esac
}

# ─── Git : config globale ─────────────────────────────────────────────────────

git_config() {
    git config --global user.email "florent.cretin@hotmail.fr"
    git config --global user.name  "Lzozoflo"
    git config --global pull.rebase false
    git config --global init.defaultBranch main
}


# ─── Git : .gitignore standard ───────────────────────────────────────────────

creatgitignore() {
    if [[ -f .gitignore ]]; then
        print_status info ".gitignore existe déjà — abandon pour éviter les doublons."
        return 1
    fi

    cat >> .gitignore << 'EOF'
*.log
*.env*
*secret*
node_modules/
build/
dist/
*out*
EOF

    print_status success ".gitignore créé."
}
