import flet as ft

from app.ui import theme

_STYLES = {
    "danger": (theme.DANGER, theme.DANGER_BG),
    "warning": (theme.WARNING, theme.WARNING_BG),
    "success": (theme.SUCCESS, theme.SUCCESS_BG),
}


def alert_badge(texte: str, variant: str = "warning") -> ft.Container:
    couleur, fond = _STYLES.get(variant, _STYLES["warning"])
    return ft.Container(
        content=ft.Text(texte, size=11, weight=ft.FontWeight.W_600, color=couleur),
        bgcolor=fond,
        padding=ft.padding.symmetric(horizontal=8, vertical=4),
        border_radius=8,
    )
