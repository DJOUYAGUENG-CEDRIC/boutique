from datetime import date, datetime

from app.config import DEVISE


def format_montant(montant: float) -> str:
    return f"{montant:,.0f} {DEVISE}".replace(",", " ")


def format_date(valeur: date | datetime | None) -> str:
    if valeur is None:
        return "-"
    return valeur.strftime("%d/%m/%Y")


def format_datetime(valeur: datetime | None) -> str:
    if valeur is None:
        return "-"
    return valeur.strftime("%d/%m/%Y %H:%M")
