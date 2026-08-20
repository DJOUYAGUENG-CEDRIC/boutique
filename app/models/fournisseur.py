from dataclasses import dataclass


@dataclass
class Fournisseur:
    id: int | None
    nom: str
    telephone: str | None = None
    adresse: str | None = None
