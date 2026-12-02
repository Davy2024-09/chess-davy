import random, chess
from levels import NiveauBot

VALEURS = {chess.PAWN: 100, chess.KNIGHT: 320, chess.BISHOP: 330, chess.ROOK: 500, chess.QUEEN: 900, chess.KING: 20000}

class ChessAI:
    def __init__(self, niveau: NiveauBot):
        self.niveau = niveau

    def evaluer_position(self, board: chess.Board) -> int:
        if board.is_checkmate():
            return -99999 if board.turn == chess.WHITE else 99999
        if board.is_stalemate() or board.is_insufficient_material():
            return 0
        score = 0
        for p, val in VALEURS.items():
            score += len(board.pieces(p, chess.WHITE)) * val - len(board.pieces(p, chess.BLACK)) * val
        return score

    def _minimax(self, board: chess.Board, prof: int, alpha: int, beta: int, est_blanc: bool) -> int:
        if prof == 0 or board.is_game_over():
            return self.evaluer_position(board)
        coups = list(board.legal_moves)
        if est_blanc:
            max_ev = -100000
            for c in coups:
                board.push(c)
                max_ev = max(max_ev, self._minimax(board, prof - 1, alpha, beta, False))
                board.pop()
                alpha = max(alpha, max_ev)
                if beta <= alpha: break
            return max_ev
        else:
            min_ev = 100000
            for c in coups:
                board.push(c)
                min_ev = min(min_ev, self._minimax(board, prof - 1, alpha, beta, True))
                board.pop()
                beta = min(beta, min_ev)
                if beta <= alpha: break
            return min_ev

    def choisir_coup(self, board: chess.Board):
        coups = list(board.legal_moves)
        if not coups: return None
        random.shuffle(coups)
        if random.random() < self.niveau.taux_erreur:
            return coups[0]
        meilleur, meilleure_val = coups[0], 100000
        for c in coups:
            board.push(c)
            val = self._minimax(board, self.niveau.profondeur - 1, -100000, 100000, True)
            board.pop()
            if val < meilleure_val:
                meilleure_val, meilleur = val, c
        return meilleur
