from pathlib import Path
from rich.markup import escape
from textual import work
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Footer, Header, Input, Label, OptionList, Tree
from textual.widgets.tree import TreeNode

from utils import (
    ROOT_REPO,
    check_terminal_size,
    get_branches,
    get_submodules,
    shutil,
    subprocess,
    tempfile,
)


class SubmoduleManagerApp(App):
    CSS = """
    #main_panes { height: 1fr; }
    #left_pane { width: 60%; height: 1fr; margin-right: 1; }
    #right_pane { width: 40%; height: 1fr; }

    .pane_title { text-style: bold; padding-left: 1; }
    #sub_tree { height: 1fr; border: solid cyan; padding: 1; }
    #branches { height: 1fr; border: solid magenta; }

    #tree_actions { height: auto; align: center middle; margin-top: 1; }
    #tree_actions Button { margin: 0 1; }
    #open_btn { min-width: 25; }

    #git_actions { height: auto; align: center middle; margin-top: 1; }
    #git_actions Button { width: 1fr; margin: 0 1; }

    #add_bar { height: auto; margin-top: 1; }
    #url_input, #path_input { width: 1fr; margin-right: 1; }
    """

    BINDINGS = [
        ("o", "open_code", "Ouvrir VS Code"),
        ("a", "open_all", "Tout déplier"),
        ("r", "refresh", "Rafraîchir"),
        ("q", "quit", "Quitter"),
    ]

    def compose(self) -> ComposeResult:
        yield Header()

        with Horizontal(id="main_panes"):
            # Colonne de gauche : Tree + actions VS Code
            with Vertical(id="left_pane"):
                yield Label("Sous-modules", classes="pane_title")
                yield Tree("Project", id="sub_tree")
                with Horizontal(id="tree_actions"):
                    yield Button("Tout déplier", id="open_all_btn")
                    yield Button("Sélectionne un module", id="open_btn", variant="primary", disabled=True)

            # Colonne de droite : Branches + actions Git
            with Vertical(id="right_pane"):
                yield Label("Branches", classes="pane_title")
                yield OptionList(id="branches")
                with Horizontal(id="git_actions"):
                    yield Button("Pull", variant="success", id="pull_btn", disabled=True)
                    yield Button("Décloner", variant="warning", id="deinit_btn", disabled=True)
                    yield Button("Supprimer", variant="error", id="delete_btn", disabled=True)

        # Barre du bas : Ajout d'un nouveau sous-module
        with Horizontal(id="add_bar"):
            yield Input(placeholder="URL du dépôt...", id="url_input")
            yield Input(placeholder="Emplacement...", id="path_input")
            yield Button("Créer / Init / Ajouter", variant="primary", id="add_btn")

        yield Footer()

    def on_mount(self) -> None:
        self.selected_sub: tuple[str, str, bool] | None = None
        self.branches: list[str] = []
        self.current_branch: str | None = None
        self.action_refresh()
        self.query_one("#sub_tree", Tree).focus()

    def action_refresh(self) -> None:
        tree = self.query_one("#sub_tree", Tree)
        bl = self.query_one("#branches", OptionList)

        prev_path = self.selected_sub[0] if self.selected_sub else None
        tree.clear()
        tree.root.expand()
        bl.clear_options()

        self.selected_sub = None
        self.branches = []
        self.current_branch = None
        self._update_buttons()

        nodes: dict[tuple[str, ...], TreeNode] = {(): tree.root}
        submodules = sorted(get_submodules(), key=lambda s: s[0].lower())

        for path, url, installed in submodules:
            parts = Path(path).parts
            for i in range(1, len(parts)):
                key = parts[:i]
                if key not in nodes:
                    nodes[key] = nodes[key[:-1]].add(f"{escape(parts[i - 1])}", expand=False)

            icon = "✅" if installed else "[red]❌[/]"
            leaf = nodes[parts[:-1]].add_leaf(
                f"{icon} {escape(parts[-1])}",
                data=(path, url, installed),
            )
            if path == prev_path:
                for p in range(1, len(parts)):
                    nodes[parts[:p]].expand()
                tree.select_node(leaf)

    def on_tree_node_highlighted(self, event: Tree.NodeHighlighted) -> None:
        data = event.node.data
        if data is None:
            self.selected_sub = None
            self.branches = []
            self.current_branch = None
            self.query_one("#branches", OptionList).clear_options()
            self._update_buttons()
            return

        if self.selected_sub != data:
            self.selected_sub = data
            self._update_buttons()
            self.load_branches(data)

    def on_option_list_option_highlighted(self, event: OptionList.OptionHighlighted) -> None:
        if event.option_list.id == "branches" and 0 <= event.option_index < len(self.branches):
            self.current_branch = self.branches[event.option_index]

    @work(exclusive=True, thread=True)
    def load_branches(self, sub: tuple[str, str, bool]) -> None:
        path, url, installed = sub
        self.call_from_thread(self._clear_branches)
        branches = get_branches(path, url, installed)
        self.call_from_thread(self._render_branches, branches)

    def _clear_branches(self) -> None:
        self.query_one("#branches", OptionList).clear_options()

    def _render_branches(self, branches: list[str]) -> None:
        bl = self.query_one("#branches", OptionList)
        self.branches = branches
        bl.clear_options()
        for b in branches:
            bl.add_option(escape(b))
        if branches:
            bl.highlighted = 0
            self.current_branch = branches[0]
        else:
            self.current_branch = None

    def _update_buttons(self) -> None:
        open_btn = self.query_one("#open_btn", Button)
        pull_btn = self.query_one("#pull_btn", Button)
        deinit_btn = self.query_one("#deinit_btn", Button)
        delete_btn = self.query_one("#delete_btn", Button)

        if not self.selected_sub:
            open_btn.label = "Sélectionne un module"
            open_btn.disabled = True
            pull_btn.disabled = True
            deinit_btn.disabled = True
            delete_btn.disabled = True
            return

        path, _, installed = self.selected_sub
        pull_btn.disabled = False
        delete_btn.disabled = False
        deinit_btn.disabled = not installed

        if installed:
            open_btn.label = f"code ~/Project/{path}"
            open_btn.disabled = False
        else:
            open_btn.label = f"Non installé : {path}"
            open_btn.disabled = True

    def on_button_pressed(self, event: Button.Pressed) -> None:
        btn = event.button.id
        if btn == "open_btn":
            self.action_open_code()
            return
        elif btn == "open_all_btn":
            self.query_one("#sub_tree", Tree).root.expand_all()
            return
        elif btn == "add_btn":
            url = self.query_one("#url_input", Input).value.strip()
            path = self.query_one("#path_input", Input).value.strip()
            if not url or not path:
                self.notify("Renseigne l'URL et l'emplacement.", severity="warning")
                return
            self.run_add(url, path)
            return

        if not self.selected_sub:
            self.notify("Aucun sous-module sélectionné.", severity="warning")
            return

        path, _, installed = self.selected_sub
        if btn == "pull_btn":
            branch = self.current_branch or "main"
            self.run_pull(path, branch)
        elif btn == "deinit_btn":
            if installed:
                self.run_deinit(path)
        elif btn == "delete_btn":
            self.run_delete(path)

    def action_open_code(self) -> None:
        if not self.selected_sub:
            return
        path, _, installed = self.selected_sub
        if not installed:
            self.notify(f"{path} n'est pas installé.", severity="warning")
            return

        target = ROOT_REPO / path
        try:
            subprocess.Popen(
                ["code", str(target)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                start_new_session=True,
            )
            self.notify(f"Ouvert : {target}")
        except FileNotFoundError:
            self.notify("Commande 'code' introuvable dans le PATH.", severity="error")

    @work(exclusive=True, thread=True)
    def run_pull(self, path: str, branch: str) -> None:
        target = str(ROOT_REPO / path)
        self.call_from_thread(self.notify, f"Pull / Switch {path} ({branch})...")
        subprocess.run(
            ["git", "-C", str(ROOT_REPO), "submodule", "update", "--init", "--remote", path],
            capture_output=True, text=True
        )
        subprocess.run(["git", "-C", target, "fetch", "--all"], capture_output=True, text=True)
        sw = subprocess.run(["git", "-C", target, "switch", branch], capture_output=True, text=True)
        pl = subprocess.run(["git", "-C", target, "pull"], capture_output=True, text=True)
        if sw.returncode == 0 and pl.returncode == 0:
            self.call_from_thread(self.notify, f"✓ {path} prêt sur {branch}", severity="information")
            self.call_from_thread(self.action_refresh)
        else:
            err = (sw.stderr or pl.stderr).strip()
            self.call_from_thread(self.notify, f"✗ Erreur : {err}", severity="error")

    @work(exclusive=True, thread=True)
    def run_deinit(self, path: str) -> None:
        self.call_from_thread(self.notify, f"Déclonage de {path}...")
        res = subprocess.run(
            ["git", "-C", str(ROOT_REPO), "submodule", "deinit", "-f", path],
            capture_output=True, text=True
        )
        if res.returncode == 0:
            self.call_from_thread(self.notify, f"✓ {path} décloné (espace libéré).", severity="information")
            self.call_from_thread(self.action_refresh)
        else:
            self.call_from_thread(self.notify, f"✗ Erreur : {res.stderr.strip()}", severity="error")

    @work(exclusive=True, thread=True)
    def run_delete(self, path: str) -> None:
        self.call_from_thread(self.notify, f"Suppression totale de {path}...")
        subprocess.run(
            ["git", "-C", str(ROOT_REPO), "submodule", "deinit", "-f", path],
            capture_output=True, text=True
        )
        rm = subprocess.run(
            ["git", "-C", str(ROOT_REPO), "rm", "-f", path],
            capture_output=True, text=True
        )
        shutil.rmtree(ROOT_REPO / ".git" / "modules" / path, ignore_errors=True)
        if rm.returncode == 0:
            self.call_from_thread(self.notify, f"✓ {path} supprimé.", severity="information")
            self.call_from_thread(self.action_refresh)
        else:
            self.call_from_thread(self.notify, f"✗ Erreur suppression : {rm.stderr.strip()}", severity="error")

    @work(exclusive=True, thread=True)
    def run_add(self, url: str, path: str) -> None:
        self.call_from_thread(self.notify, f"Ajout de {path}...")
        ls = subprocess.run(["git", "ls-remote", url], capture_output=True, text=True)
        if not ls.stdout.strip():
            self.call_from_thread(self.notify, "Dépôt vide : création du commit initial...")
            with tempfile.TemporaryDirectory() as tmp:
                subprocess.run(
                    ["git", "clone", url, tmp],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=False,
                )
                subprocess.run(
                    ["git", "-C", tmp, "commit", "--allow-empty", "-m", "Initial commit"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=False,
                )
                subprocess.run(
                    ["git", "-C", tmp, "push", "-u", "origin", "main"],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                    check=False,
                )

        res = subprocess.run(
            ["git", "-C", str(ROOT_REPO), "submodule", "add", url, path],
            capture_output=True, text=True
        )
        if res.returncode == 0:
            self.call_from_thread(self.notify, f"✓ {path} ajouté.", severity="information")
            self.call_from_thread(self._clear_add_inputs)
            self.call_from_thread(self.action_refresh)
        else:
            self.call_from_thread(self.notify, f"✗ Erreur : {res.stderr.strip()}", severity="error")

    def _clear_add_inputs(self) -> None:
        self.query_one("#url_input", Input).value = ""
        self.query_one("#path_input", Input).value = ""


if __name__ == "__main__":
    check_terminal_size()
    SubmoduleManagerApp().run()
