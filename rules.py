import chess

class ChessRules:
    @staticmethod
    def coups_legaux_case(board: chess.Board, depart: int) -> list[int]:
        return [m.to_square for m in board.legal_moves if m.from_square == depart]

    @staticmethod
    def construire_coup_valide(board: chess.Board, depart: int, arrivee: int):
        for promo in (chess.QUEEN, None):
            coup = chess.Move(depart, arrivee, promotion=promo)
            if coup in board.legal_moves:
                return coup
        return None

    @staticmethod
    def analyser_fin_partie(board: chess.Board) -> tuple[bool, str, str]:
        if board.is_checkmate():
            return (True, "Défaite", "Échec et mat ! Les Noirs gagnent.") if board.turn == chess.WHITE else (True, "Victoire", "Échec et mat ! Vous avez gagné !")
        if board.is_stalemate() or board.is_insufficient_material():
            return True, "Nul", "Partie nulle !"
        if board.is_check():
            return False, "En cours", "Échec au Roi !"
        return False, "En cours", ""
