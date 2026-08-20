import flet as ft

PRIMARY = "#2F6F4F"
PRIMARY_DARK = "#1E4A34"
ON_PRIMARY = "#FFFFFF"
BACKGROUND = "#F4F6F5"
SURFACE = "#FFFFFF"
BORDER = "#E3E7E5"
TEXT_PRIMARY = "#1B1F1D"
TEXT_SECONDARY = "#6B7570"
DANGER = "#D64545"
DANGER_BG = "#FBEAEA"
WARNING = "#B8860B"
WARNING_BG = "#FCF3DD"
SUCCESS = "#2F6F4F"
SUCCESS_BG = "#E9F3EC"

RADIUS = 12
SPACING = 16


def _configurer_fenetre(page: ft.Page) -> None:
    try:
        page.window.width = 1280
        page.window.height = 800
        page.window.min_width = 1024
        page.window.min_height = 640
    except AttributeError:
        page.window_width = 1280
        page.window_height = 800
        page.window_min_width = 1024
        page.window_min_height = 640


def apply_theme(page: ft.Page) -> None:
    page.title = "Gestion Boutique"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = BACKGROUND
    page.padding = 0
    _configurer_fenetre(page)
    page.theme = ft.Theme(
        color_scheme_seed=PRIMARY,
        use_material3=True,
        font_family="Segoe UI",
    )


def card(content: ft.Control, padding: int = SPACING) -> ft.Container:
    return ft.Container(
        content=content,
        bgcolor=SURFACE,
        border=ft.border.all(1, BORDER),
        border_radius=RADIUS,
        padding=padding,
    )


def page_title(texte: str) -> ft.Text:
    return ft.Text(texte, size=24, weight=ft.FontWeight.BOLD, color=TEXT_PRIMARY)


def section_title(texte: str) -> ft.Text:
    return ft.Text(texte, size=16, weight=ft.FontWeight.W_600, color=TEXT_PRIMARY)
