if [ -n "${BASH_VERSION:-}" ]; then
    _WS_SCRIPT="${BASH_SOURCE[0]}"
elif [ -n "${ZSH_VERSION:-}" ]; then
    _WS_SCRIPT="${(%):-%x}"
else
    _WS_SCRIPT="$0"
fi

_WS_REAL_PATH="$(readlink -f "$_WS_SCRIPT")"
DOTFILES_DIR="$(cd "$(dirname "$_WS_REAL_PATH")/.." && pwd)"
export WORKSPACE_ROOT="$(cd "$DOTFILES_DIR/.." && pwd)"

alias m="make"
alias c="clear"
alias ur="uv run"
alias gcheck="uv run --project \"$DOTFILES_DIR\" \"$DOTFILES_DIR/bin/check_git_tui.py\""
alias gsub="uv run --project \"$DOTFILES_DIR\" \"$DOTFILES_DIR/bin/git_submodule.py\""