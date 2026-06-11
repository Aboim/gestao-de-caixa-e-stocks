import flet as ft
from theme import SURFACE_VARIANT, RADIUS, SIDEBAR_WIDTH

NAV_ITEMS = [
    ("dashboard", "Dashboard", 0),
    ("inventory_2", "Produtos", 1),
    ("point_of_sale", "Vendas", 2),
    ("assignment_return", "Devoluções", 3),
]


def build_sidebar(
    page: ft.Page,
    selected_index: int,
    on_navigate,
    connected: bool,
    on_theme_toggle=None,
) -> ft.Container:
    def nav_btn(icon: str, label: str, idx: int) -> ft.Container:
        selected = idx == selected_index
        return ft.Container(
            content=ft.Row(
                [
                    ft.Icon(
                        icon,
                        size=22,
                        color=ft.Colors.PRIMARY if selected else ft.Colors.ON_SURFACE_VARIANT,
                    ),
                    ft.Text(
                        label,
                        size=14,
                        weight=ft.FontWeight.W_600 if selected else ft.FontWeight.NORMAL,
                        color=ft.Colors.ON_SURFACE if selected else ft.Colors.ON_SURFACE_VARIANT,
                    ),
                ],
                spacing=14,
                alignment=ft.MainAxisAlignment.START,
            ),
            padding=ft.padding.symmetric(horizontal=20, vertical=14),
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST if selected else None,
            border_radius=RADIUS,
            data=idx,
            on_click=lambda e: on_navigate(e.control.data),
            ink=True,
        )

    status_dot = ft.Container(
        width=8,
        height=8,
        border_radius=4,
        bgcolor=ft.Colors.GREEN_400 if connected else ft.Colors.ERROR,
    )
    status_text = ft.Text(
        "Ligado ao servidor" if connected else "Sem ligação",
        size=12,
        color=ft.Colors.ON_SURFACE_VARIANT,
    )

    return ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Container(
                            content=ft.Icon("store", size=28, color=ft.Colors.PRIMARY),
                            padding=10,
                            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
                            border_radius=RADIUS,
                        ),
                        ft.Column(
                            [
                                ft.Text("Gestão Caixa", size=18, weight=ft.FontWeight.BOLD),
                                ft.Text("Stocks e Vendas", size=12, color=ft.Colors.ON_SURFACE_VARIANT),
                            ],
                            spacing=0,
                            alignment=ft.MainAxisAlignment.CENTER,
                        ),
                    ],
                    spacing=12,
                    alignment=ft.MainAxisAlignment.START,
                ),
                ft.Container(height=32),
                *[nav_btn(icon, label, idx) for icon, label, idx in NAV_ITEMS],
                ft.Container(expand=True),
                ft.Divider(height=1, color=ft.Colors.OUTLINE_VARIANT),
                ft.Row([status_dot, status_text], spacing=8, alignment=ft.MainAxisAlignment.CENTER),
                ft.Container(height=8),
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Icon("dark_mode" if page.theme_mode == ft.ThemeMode.DARK else "light_mode", size=20),
                            ft.Text("Alternar tema", size=12),
                        ],
                        spacing=8,
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    on_click=on_theme_toggle or (lambda _: None),
                    padding=10,
                    ink=True,
                ),
            ],
            spacing=4,
            alignment=ft.MainAxisAlignment.START,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        width=SIDEBAR_WIDTH,
        padding=ft.padding.only(top=24, left=16, right=16, bottom=20),
        bgcolor=SURFACE_VARIANT,
        border=ft.Border(right=ft.BorderSide(1, ft.Colors.OUTLINE_VARIANT)),
    )
