import subprocess
from pathlib import Path

from rich.markup import escape
from textual.app import App, ComposeResult
from textual.containers import Horizontal
from textual.widgets import Button, Footer, Header, Tree
from textual.widgets.tree import TreeNode

from utils import ROOT_REPO, check_terminal_size, get_submodules


class SubmoduleLauncher(App):
    CSS = """
    #sub_tree { height: 1fr; border: solid cyan; padding: 1; }
    #action_bar { height: auto; align: center middle; margin-top: 1; }
    #action_bar Button { margin: 0 1; }
    #open_btn { min-width: 30; }
    """

    BINDINGS = [
        ("o", "open_code", "Ouvrir VS Code"),
        ("a", "open_all", "Open All"),
        ("r", "refresh", "Rafraîchir"),
        ("q", "quit", "Quitter"),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Tree("Project", id="sub_tree")
        with Horizontal(id="action_bar"):
            yield Button("Open All", id="open_all_btn")
            yield Button("Sélectionne un submodule", id="open_btn", variant="primary", disabled=True)
        yield Footer()

    def on_mount(self) -> None:
        self.selected_sub: tuple[str, bool] | None = None
        self.action_refresh()
        self.query_one("#sub_tree", Tree).focus()

    def action_refresh(self) -> None:
        tree = self.query_one("#sub_tree", Tree)
        tree.clear()
        tree.root.expand()
        self.selected_sub = None
        self._update_button()

        nodes: dict[tuple[str, ...], TreeNode] = {(): tree.root}
        submodules = sorted(get_submodules(), key=lambda s: s[0].lower())

        for path, _, installed in submodules:
            parts = Path(path).parts
            for i in range(1, len(parts)):
                key = parts[:i]
                if key not in nodes:
                    nodes[key] = nodes[key[:-1]].add(f"{escape(parts[i - 1])}", expand=False)

            icon = "✅" if installed else "[red]❌[/]"
            nodes[parts[:-1]].add_leaf(f"{icon} {escape(parts[-1])}", data=(path, installed))

    def on_tree_node_highlighted(self, event: Tree.NodeHighlighted) -> None:
        self.selected_sub = event.node.data
        self._update_button()

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "open_btn":
            self.action_open_code()
        elif event.button.id == "open_all_btn":
            self.action_open_all()

    def action_open_all(self) -> None:
        self.query_one("#sub_tree", Tree).root.expand_all()

    def _update_button(self) -> None:
        btn = self.query_one("#open_btn", Button)
        if not self.selected_sub:
            btn.label = "Sélectionne un submodule"
            btn.disabled = True
            return

        path, installed = self.selected_sub
        if installed:
            btn.label = f"code ~/Project/{path}"
            btn.disabled = False
        else:
            btn.label = f"Non installé : {path}"
            btn.disabled = True

    def action_open_code(self) -> None:
        if not self.selected_sub:
            return
        path, installed = self.selected_sub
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


if __name__ == "__main__":
    check_terminal_size()
    SubmoduleLauncher().run()