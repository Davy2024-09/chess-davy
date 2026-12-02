import chess
from ai import ChessAI
from levels import obtenir_niveau

class MoveAnalyzer:
    def __init__(self):
        self.evaluateur = ChessAI(obtenir_niveau(3))

    def evaluer_pions(self, board: chess.Board) -> float:
        return max(-15.0, min(15.0, round(self.evaluateur.evaluer_position(board) / 100.0, 1)))

    def commenter_coup(self, board_avant: chess.Board, coup: chess.Move, eval_avant: float, eval_apres: float) -> str:
        san = board_avant.san(coup)
        diff = eval_apres - eval_avant
        if "#" in san: return f"{san} : Coup fatal ! Échec et mat."
        if "+" in san: return f"{san} : Échec ! Le Roi est sous pression."
        if board_avant.is_castling(coup): return f"{san} : Excellent ! Le Roi est à l'abri."
        if diff >= 1.5: return f"{san} : Coup brillant ! Net avantage."
        if diff <= -2.0: return f"{san} : Gaffe ! Perte de matériel."
        if diff <= -0.9: return f"{san} : Imprécision."
        if coup.to_square in (chess.D4, chess.E4, chess.D5, chess.E5): return f"{san} : Bon contrôle du centre."
        return f"{san} : Coup solide."
