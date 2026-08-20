from dataclasses import dataclass


@dataclass
class Categorie:
    id: int | None
    nom: str
    categorie_parent_id: int | None = None
