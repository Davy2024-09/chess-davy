import chess, flet as ft
from game import ChessGameController
from rules import ChessRules
from levels import NIVEAUX_ENTRAINEMENT

BG_DARK, BG_CARD, GREEN_ACCENT = "#302E2B", "#262421", "#81B64C"
SQUARE_LIGHT, SQUARE_DARK, SQUARE_SELECT, SQUARE_LAST = "#EBECD0", "#739552", "#F5F682", "#BACA44"

class ChessDavyUI:
    def __init__(self, page: ft.Page):
        self.page = page
        self.game = ChessGameController()
        self.case_sel = None
        self.coups_possibles = []
        self.cases_ui = {}
        self.page.title = "chess.Davy"
        self.page.theme_mode = ft.ThemeMode.DARK
        self.page.bgcolor = BG_DARK
        self.page.padding = 12
        self.page.vertical_alignment = ft.MainAxisAlignment.SPACE_BETWEEN
        self.page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
        self._construire_interface()
        self.rafraichir()

    def _construire_interface(self):
        self.stats_txt = ft.Text("", size=12, color="#BABABA")
        header = ft.Container(
            bgcolor=BG_CARD, padding=12, border_radius=10,
            content=ft.Row([
                ft.Row([ft.Icon(ft.Icons.SHIELD, color=GREEN_ACCENT, size=24), ft.Text("chess.Davy", size=20, weight=ft.FontWeight.BOLD, color="white")], spacing=6),
                self.stats_txt,
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        )

        self.adversaire_nom = ft.Text("", size=15, weight=ft.FontWeight.BOLD, color="white")
        self.adversaire_desc = ft.Text("", size=11, color="#A0A0A0")
        self.eval_txt = ft.Text("0.0", size=13, weight=ft.FontWeight.BOLD, color=GREEN_ACCENT)
        barre_adversaire = ft.Container(
            bgcolor=BG_CARD, padding=10, border_radius=8,
            content=ft.Row([
                ft.Row([
                    ft.Container(content=ft.Icon(ft.Icons.SMART_TOY, color="white", size=20), bgcolor="#3D3B38", padding=6, border_radius=6),
                    ft.Column([self.adversaire_nom, self.adversaire_desc], spacing=1),
                ], spacing=10),
                ft.Container(content=self.eval_txt, bgcolor="#1E1C1A", padding=8, border_radius=6),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
        )

        lignes = []
        for rang in range(7, -1, -1):
            row_cells = []
            for col in range(8):
                idx = rang * 8 + col
                cell = ft.Container(
                    content=ft.Text("", size=27, weight=ft.FontWeight.BOLD),
                    width=41, height=41, alignment=ft.Alignment(0, 0),
                    on_click=lambda e, i=idx: self._on_case_click(i),
                )
                self.cases_ui[idx] = cell
                row_cells.append(cell)
            lignes.append(ft.Row(row_cells, alignment=ft.MainAxisAlignment.CENTER, spacing=0))

        echiquier_box = ft.Container(content=ft.Column(lignes, spacing=0), border=ft.border.all(3, "#1E1C1A"), border_radius=6)

        self.analyse_txt = ft.Text("", size=12, color="#E2E8F0", max_lines=2)
        carte_analyse = ft.Container(
            bgcolor=BG_CARD, padding=10, border_radius=8,
            border=ft.border.only(left=ft.border.BorderSide(4, GREEN_ACCENT)),
            content=ft.Row([ft.Icon(ft.Icons.PSYCHOLOGY, color=GREEN_ACCENT, size=22), ft.Container(content=self.analyse_txt, expand=True)], spacing=10),
        )

        self.dropdown_niveau = ft.Dropdown(
            value="1", width=185, bgcolor=BG_CARD, border_color="#45423E", text_size=13,
            on_change=self._changer_niveau,
            options=[ft.dropdown.Option(str(n.id), f"{n.nom} ({n.elo})") for n in NIVEAUX_ENTRAINEMENT],
        )

        controles = ft.Row([
            self.dropdown_niveau,
            ft.Button("Annuler", icon=ft.Icons.UNDO, bgcolor="#3D3B38", color="white", on_click=self._annuler_coup),
            ft.Button("Rejouer", icon=ft.Icons.PLAY_ARROW, bgcolor=GREEN_ACCENT, color="white", on_click=self._nouvelle_partie),
        ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)

        self.page.add(header, barre_adversaire, echiquier_box, carte_analyse, controles)

    def rafraichir(self):
        prog = self.game.db.obtenir_progression()
        self.stats_txt.value = f"V:{prog['victoires']} N:{prog['nuls']} D:{prog['defaites']}"
        self.adversaire_nom.value = f"{self.game.niveau.nom} ({self.game.niveau.elo})"
        self.adversaire_desc.value = self.game.niveau.description
        ev = self.game.evaluation_actuelle
        self.eval_txt.value = f"+{ev}" if ev > 0 else f"{ev}"
        self.eval_txt.color = GREEN_ACCENT if ev >= 0 else "#F43F5E"
        self.analyse_txt.value = self.game.commentaire_analyse

        dernier = self.game.dernier_coup
        for rang in range(8):
            for col in range(8):
                idx = rang * 8 + col
                cell = self.cases_ui[idx]
                est_claire = (rang + col) % 2 == 1
                if idx == self.case_sel: cell.bgcolor = SQUARE_SELECT
                elif idx in self.coups_possibles: cell.bgcolor = "#A3D160" if est_claire else "#5C8A38"
                elif dernier and idx in (dernier.from_square, dernier.to_square): cell.bgcolor = SQUARE_LAST
                else: cell.bgcolor = SQUARE_LIGHT if est_claire else SQUARE_DARK
                cell.content.value = self.game.state.symbole_case(idx)
                cell.content.color = "#FFFFFF" if self.game.state.est_blanche(idx) else "#1E1C1A"
        self.page.update()

    def _on_case_click(self, idx: int):
        if self.game.partie_finie: return
        if self.case_sel is not None and idx in self.coups_possibles:
            ok, msg = self.game.jouer_coup_humain(self.case_sel, idx)
            self.case_sel, self.coups_possibles = None, []
            if msg and self.game.partie_finie: self.game.commentaire_analyse = msg
            self.rafraichir()
            if ok and not self.game.partie_finie:
                _, msg_ia = self.game.jouer_tour_ia()
                if msg_ia and self.game.partie_finie: self.game.commentaire_analyse = msg_ia
                self.rafraichir()
            return
        if self.game.state.board.turn == chess.WHITE and self.game.state.est_blanche(idx):
            self.case_sel = idx
            self.coups_possibles = ChessRules.coups_legaux_case(self.game.state.board, idx)
        else:
            self.case_sel, self.coups_possibles = None, []
        self.rafraichir()

    def _changer_niveau(self, e):
        self.game.demarrer_nouvelle_partie(niveau_id=int(e.control.value))
        self.case_sel, self.coups_possibles = None, []
        self.rafraichir()

    def _annuler_coup(self, e):
        self.game.annuler_dernier_tour()
        self.case_sel, self.coups_possibles = None, []
        self.rafraichir()

    def _nouvelle_partie(self, e):
        self.game.demarrer_nouvelle_partie()
        self.case_sel, self.coups_possibles = None, []
        self.rafraichir()
