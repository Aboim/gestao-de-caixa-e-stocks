import flet as ft
from client import StockSystemAPI
from theme import apply_theme, PADDING_PAGE
from components.sidebar import build_sidebar
from views.dashboard_view import DashboardView
from views.products_view import ProductsView
from views.sales_view import SalesView
from views.returns_view import ReturnsView
from views.caixa_view import CaixaView
from views.login_view import LoginView

# Índices das vistas: 0=Dashboard, 1=Produtos, 2=Vendas, 3=Devoluções, 4=Caixa
ADMIN_INDICES = (0, 1, 2, 3)


async def main(page: ft.Page):
    page.title = "Gestão de Caixa e Stocks"
    page.padding = 0
    page.spacing = 0
    page.theme_mode = ft.ThemeMode.DARK
    page.window_min_width = 800
    page.window_min_height = 500

    apply_theme(page)

    api = StockSystemAPI()
    content_area = ft.Container(expand=True)
    logged_in = False
    selected_index = 4  # Caixa por defeito

    connected = True

    async def check_connection():
        nonlocal connected
        connected = await api.check_connection()
        sidebar_ref.content = build_sidebar(
            page, selected_index, on_navigate, connected, on_theme_toggle
        )
        sidebar_ref.update()

    page.run_task(check_connection)

    def set_logged_in(value: bool):
        nonlocal logged_in
        logged_in = value

    def on_navigate(idx: int):
        nonlocal selected_index
        selected_index = idx
        sidebar_ref.content = build_sidebar(
            page, selected_index, on_navigate, connected, on_theme_toggle
        )
        sidebar_ref.update()
        page.run_task(load_view, idx)

    def on_go_home():
        on_navigate(0)

    def on_go_caixa():
        on_navigate(4)

    def on_theme_toggle(_):
        if page.theme_mode == ft.ThemeMode.DARK:
            page.theme_mode = ft.ThemeMode.LIGHT
        else:
            page.theme_mode = ft.ThemeMode.DARK
        sidebar_ref.content = build_sidebar(
            page, selected_index, on_navigate, connected, on_theme_toggle
        )
        sidebar_ref.update()
        page.update()

    async def load_view(index: int):
        if index in ADMIN_INDICES and not logged_in:
            async def on_login_success():
                set_logged_in(True)
                await load_view(index)

            def on_login_cancel(_=None):
                on_navigate(4)

            view = await LoginView(
                page,
                api,
                on_success=lambda: page.run_task(on_login_success),
                on_cancel=lambda: on_login_cancel(),
            )
            content_area.content = view.controls[0]
            content_area.update()
            return

        content_area.content = ft.Container(
            content=ft.Column(
                [ft.ProgressRing(), ft.Text("A carregar...", size=14, color="#B0B0B0")],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            expand=True,
            alignment=ft.Alignment.CENTER,
        )
        content_area.update()
        try:
            if index == 0:
                view = await DashboardView(page, api, on_navigate, on_go_caixa, on_logout=lambda: (set_logged_in(False), on_go_caixa()))
            elif index == 1:
                view = await ProductsView(page, api, on_navigate, on_go_home)
            elif index == 2:
                view = await SalesView(page, api, on_navigate, on_go_home)
            elif index == 3:
                view = await ReturnsView(page, api, on_navigate, on_go_home)
            else:
                view = await CaixaView(page, api, on_navigate, on_go_home)
            content_area.content = view.controls[0]
        except Exception as e:
            content_area.content = ft.Container(
                content=ft.Column(
                    [
                        ft.Text("Erro ao carregar", size=20, weight=ft.FontWeight.BOLD, color="#EF5350"),
                        ft.Text(str(e), size=14, selectable=True, color="#E0E0E0"),
                    ],
                    spacing=16,
                    scroll=ft.ScrollMode.AUTO,
                ),
                padding=PADDING_PAGE,
            )
        content_area.update()

    sidebar_ref = ft.Container(
        content=build_sidebar(page, selected_index, on_navigate, connected, on_theme_toggle),
    )

    layout = ft.Row(
        [sidebar_ref, content_area],
        expand=True,
        spacing=0,
    )
    page.add(layout)
    page.run_task(load_view, 4)


if __name__ == "__main__":
    ft.app(target=main)
