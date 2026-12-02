import chess

SYMBOLES = {"P": "♙", "N": "♘", "B": "♗", "R": "♖", "Q": "♕", "K": "♔", "p": "♟", "n": "♞", "b": "♝", "r": "♜", "q": "♛", "k": "♚"}

class ChessBoardState:
    def __init__(self):
        self.board = chess.Board()

    def reset(self):
        self.board.reset()

    def symbole_case(self, idx: int) -> str:
        p = self.board.piece_at(idx)
        return SYMBOLES[p.symbol()] if p else ""

    def est_blanche(self, idx: int) -> bool:
        p = self.board.piece_at(idx)
        return p.color == chess.WHITE if p else False
