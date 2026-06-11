import flet as ft
from client import StockSystemAPI
from theme import PADDING_PAGE, PADDING_CARD, RADIUS, PRIMARY, ON_PRIMARY, CARD_BG, CARD_BORDER, TEXT_TITLE, TEXT_MUTED, CARD_SPACING


class DashboardView:
    def __init__(self, page: ft.Page, api: StockSystemAPI, on_navigate=None, on_go_caixa=None, on_logout=None):
        self.page = page
        self.api = api
        self.on_navigate = on_navigate
        self.on_go_caixa = on_go_caixa or (lambda: None)
        self.on_logout = on_logout or (lambda: None)
        self.controls = []

    def __await__(self):
        return self._build_async().__await__()

    async def _build_async(self):
        products = await self.api.get_products(0, 100)
        sales = await self.api.get_sales(0, 100)
        returns = await self.api.get_returns(0, 100)

        total_products = len(products)
        stock_value = sum((p.get("stock", 0) or 0) * (p.get("price", 0) or 0) for p in products)
        sales_count = len(sales)
        revenue = sum((s.get("total", 0) or 0) for s in sales)
        returns_count = len(returns)

        def card(title: str, value: str, accent_color: str):
            return ft.Container(
                content=ft.Column(
                    [
                        ft.Text(
                            value,
                            size=22,
                            weight=ft.FontWeight.BOLD,
                            color=accent_color,
                            no_wrap=True,
                            overflow=ft.TextOverflow.ELLIPSIS,
                        ),
                        ft.Text(title, size=13, color=TEXT_MUTED),
                    ],
                    spacing=4,
                    horizontal_alignment=ft.CrossAxisAlignment.START,
                ),
                padding=PADDING_CARD,
                bgcolor=CARD_BG,
                border=ft.Border.all(1, CARD_BORDER),
                border_radius=RADIUS,
                width=200,
            )

        cards_row = ft.Row(
            [
                card("Produtos", str(total_products), "#4DB6AC"),
                card("Valor em stock", "€" + f"{stock_value:.2f}", "#4DB6AC"),
                card("Vendas", str(sales_count), "#FFB74D"),
                card("Receita", "€" + f"{revenue:.2f}", "#81C784"),
                card("Devoluções", str(returns_count), "#E57373"),
            ],
            wrap=True,
            spacing=CARD_SPACING,
            run_spacing=CARD_SPACING,
        )

        b_produtos = ft.ElevatedButton(
            "Produtos",
            style=ft.ButtonStyle(bgcolor=PRIMARY, color=ON_PRIMARY),
            on_click=lambda _: self.on_navigate(1) if self.on_navigate else None,
        )
        b_vendas = ft.ElevatedButton(
            "Vendas",
            style=ft.ButtonStyle(bgcolor=PRIMARY, color=ON_PRIMARY),
            on_click=lambda _: self.on_navigate(2) if self.on_navigate else None,
        )
        b_devolucoes = ft.ElevatedButton(
            "Devoluções",
            style=ft.ButtonStyle(bgcolor=PRIMARY, color=ON_PRIMARY),
            on_click=lambda _: self.on_navigate(3) if self.on_navigate else None,
        )
        b_voltar_caixa = ft.OutlinedButton("← Voltar à Caixa", on_click=lambda _: self.on_go_caixa())
        b_logout = ft.TextButton("Terminar sessão", on_click=lambda _: self.on_logout())

        layout = ft.Container(
            content=ft.Column(
                [
                    ft.Row(
                        [
                            b_voltar_caixa,
                            ft.Text("Administração", size=24, weight=ft.FontWeight.BOLD, color=TEXT_TITLE),
                            ft.Container(expand=True),
                            b_logout,
                        ],
                        spacing=12,
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Container(height=8),
                    ft.Divider(height=1, color=CARD_BORDER),
                    ft.Container(height=28),
                    cards_row,
                    ft.Container(height=32),
                    ft.Text("Secções:", size=14, color=TEXT_MUTED),
                    ft.Container(height=8),
                    ft.Row([b_produtos, b_vendas, b_devolucoes], spacing=12, wrap=True),
                ],
                spacing=0,
                expand=True,
                scroll=ft.ScrollMode.AUTO,
            ),
            padding=PADDING_PAGE,
            expand=True,
        )
        self.controls = [layout]
        return self
