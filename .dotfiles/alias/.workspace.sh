if [ -n "${BASH_VERSION:-}" ]; then
    _WS_SCRIPT="${BASH_SOURCE[0]}"
elif [ -n "${ZSH_VERSION:-}" ]; then
    _WS_SCRIPT="${(%):-%x}"
else
    _WS_SCRIPT="$0"
fi

_WS_REAL_PATH="$(readlink -f "$_WS_SCRIPT")"
export DOTFILES_PATH="$(cd "$(dirname "$_WS_REAL_PATH")/.." && pwd)"
export WORKSPACE_ROOT="$(cd "$DOTFILES_PATH/.." && pwd)"

alias als="code $DOTFILES_PATH"
alias sauce="source ~/.zshrc"
alias tals="cd $DOTFILES_PATH"
alias alshome="code ~/.zshrc"
_ALIAS="$DOTFILES_PATH/alias"
if [ -d "$_ALIAS" ]; then
    # (N) évite une erreur si le dossier est vide
    printf "all .dotfiles.alias sourced :\n\n"
    for file in "$_ALIAS"/**/*.zsh(N); do
        [[ "$file:t" == ".zshrc" ]] && continue
        source "$file"
        printf "Chargé : %s\n" "$file"
    done
fi

ln -sfn $DOTFILES_PATH/snippets $HOME/.config/Code/User/snippets

alias m="make"
alias c="clear"

alias gcode='uv run --project "$DOTFILES_PATH" "$DOTFILES_PATH/bin/gcode.py"'
alias gcheck='uv run --project "$DOTFILES_PATH" "$DOTFILES_PATH/bin/gcheck.py"'
alias gsubmodule='uv run --project "$DOTFILES_PATH" "$DOTFILES_PATH/bin/gsubmodule.py"'
