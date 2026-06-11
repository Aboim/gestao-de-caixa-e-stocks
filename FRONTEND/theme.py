# Tema e constantes de design do frontend (tema escuro)
import flet as ft

# Cores principais (teal) + tema escuro
PRIMARY = "#00796B"
ON_PRIMARY = "#FFFFFF"
# Superfícies e fundos (escuro)
BACKGROUND = "#121212"
SURFACE_VARIANT = "#2A2D3E"
CARD_BG = "#1E1E1E"
CARD_BORDER = "#333333"
# Texto (claro sobre escuro)
TEXT_TITLE = "#FFFFFF"
TEXT_BODY = "#E0E0E0"
TEXT_MUTED = "#B0B0B0"
ERROR = "#EF5350"
SUCCESS = "#66BB6A"

# Espaçamento
PADDING_PAGE = 24
PADDING_CARD = 20
RADIUS = 12
SIDEBAR_WIDTH = 260
CARD_SPACING = 24  # espaçamento entre cartões


def apply_theme(page: ft.Page) -> None:
    """Tema escuro com acento teal."""
    page.theme_mode = ft.ThemeMode.DARK
    page.theme = ft.Theme(
        color_scheme=ft.ColorScheme(
            primary=PRIMARY,
            on_primary=ON_PRIMARY,
            surface=BACKGROUND,
            error=ERROR,
        ),
    )
    page.dark_theme = page.theme
