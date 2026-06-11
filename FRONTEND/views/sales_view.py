import flet as ft
from client import StockSystemAPI
from theme import PADDING_PAGE, RADIUS, PRIMARY, ON_PRIMARY, CARD_BG, CARD_BORDER, TEXT_TITLE, TEXT_MUTED, ERROR


def _group_sales_by_transaction(sales: list) -> list:
    """Agrupa linhas de venda por transaction_id. Exclui linhas totalmente devolvidas (quantity <= 0)."""
    groups = {}
    for s in sales:
        if (s.get("quantity") or 0) <= 0:
            continue
        tid = s.get("transaction_id") if s.get("transaction_id") is not None else f"legacy-{s.get('id')}"
        if tid not in groups:
            groups[tid] = []
        groups[tid].append(s)
    ordered = sorted(groups, key=lambda x: (groups[x][0].get("id") or 0), reverse=True)
    return [groups[k] for k in ordered]


class SalesView:
    def __init__(self, page: ft.Page, api: StockSystemAPI, on_navigate=None, on_go_home=None):
        self.page = page
        self.api = api
        self.on_navigate = on_navigate
        self.on_go_home = on_go_home or (lambda: None)
        self.controls = []
        self._product_names = {}

    def __await__(self):
        return self._build_async().__await__()

    def _product_name(self, pid) -> str:
        return self._product_names.get(pid, f"#{pid}")

    async def _build_async(self):
        self.sales = await self.api.get_sales(0, 500)
        products = await self.api.get_products(0, 500)
        self._product_names = {p.get("id"): (p.get("name") or "") for p in products if p.get("id") is not None}

        self.transactions_column = ft.Column(
            [],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            spacing=16,
        )
        self._empty_msg = ft.Container(
            content=ft.Column(
                [
                    ft.Text("🛒", size=48),
                    ft.Text("Nenhuma venda. Registe a primeira.", size=16, color=TEXT_MUTED),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            ),
            alignment=ft.Alignment.CENTER,
            expand=True,
        )
        self.content_holder = ft.Container(content=None, expand=True)

        self._fill_transactions()

        self.product_dropdown = ft.Dropdown(
            label="Produto",
            options=[ft.dropdown.Option(str(p.get("id")), p.get("name") or "") for p in products],
            border=ft.InputBorder.OUTLINE,
        )
        self.quantity_field = ft.TextField(
            label="Quantidade",
            border=ft.InputBorder.OUTLINE,
            value="1",
            keyboard_type=ft.KeyboardType.NUMBER,
        )

        async def save(_):
            if not self.product_dropdown.value:
                self._snack("Selecione um produto.", False)
                return
            try:
                qty = int(self.quantity_field.value or 1)
            except ValueError:
                self._snack("Quantidade inválida.", False)
                return
            result = await self.api.create_sale_transaction([
                {"product_id": int(self.product_dropdown.value), "quantity": qty},
            ])
            self._close_dialog()
            if result is not None:
                self._snack("Venda registada.", True)
            else:
                self._snack("Erro (ex.: stock insuficiente).", False)
            await self.refresh()

        self.dialog = ft.AlertDialog(
            title=ft.Text("Nova venda"),
            content=ft.Column([self.product_dropdown, self.quantity_field], tight=True, spacing=12),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: self._close_dialog()),
                ft.FilledButton("Registar", on_click=save),
            ],
        )

        header = ft.Row(
            [
                ft.OutlinedButton("← Voltar à Home", on_click=lambda _: self.on_go_home()),
                ft.Text("Vendas", size=24, weight=ft.FontWeight.BOLD, color=TEXT_TITLE),
                ft.Container(expand=True),
                ft.ElevatedButton(
                    "Nova venda",
                    style=ft.ButtonStyle(bgcolor=PRIMARY, color=ON_PRIMARY),
                    on_click=self._open_dialog,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        layout = ft.Container(
            content=ft.Column(
                [
                    header,
                    ft.Divider(height=1, color=CARD_BORDER),
                    ft.Container(height=16),
                    ft.Container(
                        content=self.content_holder,
                        border=ft.Border.all(1, CARD_BORDER),
                        border_radius=RADIUS,
                        padding=0,
                        expand=True,
                    ),
                ],
                expand=True,
            ),
            padding=PADDING_PAGE,
            expand=True,
        )
        self.controls = [layout]
        return self

    def _fill_transactions(self):
        """Preenche a coluna com cartões por transação (venda com vários produtos). Exclui linhas totalmente devolvidas."""
        self.transactions_column.controls.clear()
        if not self.sales:
            self.content_holder.content = self._empty_msg
            return
        groups = _group_sales_by_transaction(self.sales)
        if not groups:
            self.content_holder.content = self._empty_msg
            return
        self.content_holder.content = self.transactions_column
        for lines in groups:
            tid = lines[0].get("transaction_id")
            total_venda = sum(s.get("total") or 0 for s in lines)
            label = f"Venda #{tid}" if tid is not None else f"Venda (linha {lines[0].get('id')})"
            if len(lines) == 1:
                sub = "1 artigo"
            else:
                sub = f"{len(lines)} artigos"
            card_content = ft.Column(
                [
                    ft.Row(
                        [
                            ft.Text(label, size=16, weight=ft.FontWeight.W_600, color=TEXT_TITLE),
                            ft.Text(sub, size=13, color=TEXT_MUTED),
                            ft.Container(expand=True),
                            ft.Text(f"Total: €{total_venda:.2f}", size=16, weight=ft.FontWeight.BOLD, color=PRIMARY),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    ft.Divider(height=1, color=CARD_BORDER),
                    ft.Column(
                        [
                            ft.Row(
                                [
                                    ft.Text(self._product_name(s.get("product_id")), size=13, color=TEXT_TITLE, expand=2),
                                    ft.Text(str(s.get("quantity")), size=13, color=TEXT_MUTED, expand=1),
                                    ft.Text(f"€{(s.get('total') or 0):.2f}", size=13, color=TEXT_MUTED),
                                ],
                                spacing=8,
                            )
                            for s in lines
                        ],
                        spacing=4,
                    ),
                ],
                spacing=12,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            )
            card = ft.Container(
                content=card_content,
                bgcolor=CARD_BG,
                border=ft.Border.all(1, CARD_BORDER),
                border_radius=RADIUS,
                padding=16,
            )
            self.transactions_column.controls.append(card)

    def _snack(self, msg: str, success: bool):
        self.page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=PRIMARY if success else ERROR)
        self.page.snack_bar.open = True
        self.page.update()

    def _close_dialog(self):
        self.dialog.open = False
        try:
            if self.dialog in self.page.overlay:
                self.page.overlay.remove(self.dialog)
        except (ValueError, AttributeError):
            pass
        self.page.update()

    def _open_dialog(self, _):
        self.product_dropdown.options = [
            ft.dropdown.Option(str(pid), name) for pid, name in self._product_names.items()
        ]
        self.product_dropdown.value = None
        self.quantity_field.value = "1"
        self.page.overlay.append(self.dialog)
        self.dialog.open = True
        self.page.update()

    async def refresh(self):
        self.sales = await self.api.get_sales(0, 500)
        products = await self.api.get_products(0, 500)
        self._product_names = {p.get("id"): (p.get("name") or "") for p in products if p.get("id") is not None}
        self._fill_transactions()
        self.page.update()
