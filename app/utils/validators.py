def parse_nombre(texte: str) -> float | None:
    if texte is None:
        return None
    texte = texte.strip().replace(",", ".")
    if not texte:
        return None
    try:
        return float(texte)
    except ValueError:
        return None


def parse_entier(texte: str) -> int | None:
    valeur = parse_nombre(texte)
    return int(valeur) if valeur is not None else None
