import chess
from board import ChessBoardState
from rules import ChessRules
from ai import ChessAI
from analysis import MoveAnalyzer
from levels import obtenir_niveau
from database import DatabaseManager

class ChessGameController:
    def __init__(self):
        self.db = DatabaseManager()
        self.state = ChessBoardState()
        self.niveau = obtenir_niveau(1)
        self.ai = ChessAI(self.niveau)
        self.analyzer = MoveAnalyzer()
        self.partie_finie = False
        self.dernier_coup = None
        self.evaluation_actuelle = 0.0
        self.commentaire_analyse = "Choisis une pièce blanche pour commencer."
        self.historique_san = []

    def demarrer_nouvelle_partie(self, niveau_id: int = None):
        if niveau_id is not None:
            self.niveau = obtenir_niveau(niveau_id)
            self.ai = ChessAI(self.niveau)
        self.state.reset()
        self.partie_finie = False
        self.dernier_coup = None
        self.evaluation_actuelle = 0.0
        self.historique_san = []
        self.commentaire_analyse = f"Partie contre {self.niveau.nom} ({self.niveau.elo} Elo)."

    def jouer_coup_humain(self, depart: int, arrivee: int) -> tuple[bool, str]:
        if self.partie_finie: return False, ""
        coup = ChessRules.construire_coup_valide(self.state.board, depart, arrivee)
        if not coup: return False, "Déplacement invalide."
        board_avant = self.state.board.copy()
        eval_avant = self.evaluation_actuelle
        san = board_avant.san(coup)
        self.state.board.push(coup)
        self.dernier_coup = coup
        self.historique_san.append(san)
        self.evaluation_actuelle = self.analyzer.evaluer_pions(self.state.board)
        self.commentaire_analyse = self.analyzer.commenter_coup(board_avant, coup, eval_avant, self.evaluation_actuelle)
        fin, res, msg = ChessRules.analyser_fin_partie(self.state.board)
        if fin:
            self.partie_finie = True
            self.db.enregistrer_partie(f"{self.niveau.nom} ({self.niveau.elo})", res, len(self.historique_san), self.niveau.id)
        return True, msg

    def jouer_tour_ia(self) -> tuple[bool, str]:
        if self.partie_finie or self.state.board.turn != chess.BLACK: return False, ""
        coup_ia = self.ai.choisir_coup(self.state.board)
        if not coup_ia: return False, ""
        san = self.state.board.san(coup_ia)
        self.state.board.push(coup_ia)
        self.dernier_coup = coup_ia
        self.historique_san.append(san)
        self.evaluation_actuelle = self.analyzer.evaluer_pions(self.state.board)
        fin, res, msg = ChessRules.analyser_fin_partie(self.state.board)
        if fin:
            self.partie_finie = True
            self.db.enregistrer_partie(f"{self.niveau.nom} ({self.niveau.elo})", res, len(self.historique_san), self.niveau.id)
        return True, msg

    def annuler_dernier_tour(self):
        if len(self.state.board.move_stack) < 2 or self.partie_finie: return
        for _ in range(2):
            self.state.board.pop()
            if self.historique_san: self.historique_san.pop()
        self.dernier_coup = self.state.board.peek() if self.state.board.move_stack else None
        self.evaluation_actuelle = self.analyzer.evaluer_pions(self.state.board)
        self.commentaire_analyse = "Coup annulé."
