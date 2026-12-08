alias pynorme="uv run flake8 --exclude=.venv"
alias pycache='find . -type d -name "__pycache__" -not -path "./.venv/*" -exec rm -rf {} +'

alias uvr="uv run"
alias uvrp="uvr --project"

uvrm() {
    local mod="${1#./}"      # Supprime le préfixe "./" s'il existe
    mod="${mod%.py}"         # Supprime l'extension ".py"
    mod="${mod//\//.}"       # Remplace tous les "/" par des "."
    shift                    # Retire le chemin de la liste des arguments
    uv run -m "$mod" "$@"    # Exécute uv avec les éventuels arguments restants
}


# 1. uv init  
#     used to creat the pyproject.toml with all dependencies
# 1. uv add "lib_name" | uv remove "lib_name"  
#     used to install a new library and del form venv
# 1. uv run "file.py" (pv file.py)  
#     used to run the programe
# 1. uv sync  
#     used to install all dependencies form pyproject.toml when its clone
