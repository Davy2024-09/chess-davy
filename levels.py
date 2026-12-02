from dataclasses import dataclass

@dataclass
class NiveauBot:
    id: int
    nom: str
    elo: int
    profondeur: int
    taux_erreur: float
    description: str

NIVEAUX_ENTRAINEMENT = [
    NiveauBot(1, "Martin", 250, 1, 0.65, "Débutant total, fait souvent des erreurs."),
    NiveauBot(2, "Julie", 700, 1, 0.25, "Joue vite mais laisse parfois des pièces."),
    NiveauBot(3, "Karim", 1250, 2, 0.10, "Solide tactiquement, punit les gaffes."),
    NiveauBot(4, "DavyBot", 1800, 3, 0.0, "Maître du club : précis et impitoyable."),
]

def obtenir_niveau(niveau_id: int) -> NiveauBot:
    return next((n for n in NIVEAUX_ENTRAINEMENT if n.id == niveau_id), NIVEAUX_ENTRAINEMENT[0])
