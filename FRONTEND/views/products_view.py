import flet as ft
from client import StockSystemAPI
from theme import PADDING_PAGE, RADIUS, PRIMARY, ON_PRIMARY, CARD_BG, CARD_BORDER, TEXT_TITLE, TEXT_MUTED, ERROR


class ProductsView:
    def __init__(self, page: ft.Page, api: StockSystemAPI, on_navigate=None, on_go_home=None):
        self.page = page
        self.api = api
        self.on_navigate = on_navigate
        self.on_go_home = on_go_home or (lambda: None)
        self.controls = []

    def __await__(self):
        return self._build_async().__await__()

    async def _build_async(self):
        self.products = await self.api.get_products()

        self.table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("ID", weight=ft.FontWeight.W_600)),
                ft.DataColumn(ft.Text("Nome", weight=ft.FontWeight.W_600)),
                ft.DataColumn(ft.Text("Preço", weight=ft.FontWeight.W_600)),
                ft.DataColumn(ft.Text("Stock", weight=ft.FontWeight.W_600)),
                ft.DataColumn(ft.Text("Ações", weight=ft.FontWeight.W_600)),
            ],
            rows=[],
            border=ft.Border.all(1, CARD_BORDER),
            border_radius=RADIUS,
            heading_row_color="#2C2C2C",
            horizontal_lines=ft.BorderSide(1, CARD_BORDER),
        )

        async def delete_product(pid: int):
            ok = await self.api.delete_product(pid)
            if ok:
                self._snack("Produto eliminado.", True)
            else:
                self._snack("Erro ao eliminar.", False)
            await self.refresh()

        def update_rows():
            self.table.rows.clear()
            for p in self.products:
                stock = p.get("stock", 0) or 0
                low = stock < 5
                stock_cell = ft.Row(
                    [
                        ft.Text(str(stock), size=13, color="#C62828"),
                        ft.Text("⚠", size=12) if low else ft.Container(),
                    ],
                    spacing=4,
                ) if low else ft.Text(str(stock), size=13)
                row = ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(p.get("id")), size=13)),
                        ft.DataCell(ft.Text(p.get("name") or "", size=13)),
                        ft.DataCell(ft.Text(f"€{(p.get('price') or 0):.2f}", size=13)),
                        ft.DataCell(stock_cell),
                        ft.DataCell(
                            ft.Row(
                                [
                                    ft.TextButton("Editar", data=p, on_click=self._open_edit),
                                    ft.TextButton("Eliminar", data=p.get("id"), on_click=lambda e: self.page.run_task(delete_product, e.control.data)),
                                ],
                                spacing=8,
                            )
                        ),
                    ]
                )
                self.table.rows.append(row)
        self._update_rows = update_rows
        update_rows()

        self.name_field = ft.TextField(label="Nome", border=ft.InputBorder.OUTLINE, expand=True)
        self.price_field = ft.TextField(label="Preço (€)", border=ft.InputBorder.OUTLINE, keyboard_type=ft.KeyboardType.NUMBER)
        self.stock_field = ft.TextField(label="Stock", border=ft.InputBorder.OUTLINE, keyboard_type=ft.KeyboardType.NUMBER)

        async def save(_):
            name = (self.name_field.value or "").strip()
            try:
                price = float(self.price_field.value or 0)
                stock = int(self.stock_field.value or 0)
            except ValueError:
                self._snack("Preço e stock devem ser números.", False)
                return
            if not name:
                self._snack("Nome é obrigatório.", False)
                return
            data = {"name": name, "price": price, "stock": stock}
            editing_id = getattr(self, "_editing_id", None)
            if editing_id is not None:
                result = await self.api.update_product(editing_id, data)
            else:
                result = await self.api.create_product(data)
            self._close_dialog()
            if result is not None:
                self._snack("Produto guardado.", True)
            else:
                self._snack("Erro ao guardar.", False)
            await self.refresh()

        self.dialog = ft.AlertDialog(
            title=ft.Text("Produto"),
            content=ft.Column(
                [self.name_field, self.price_field, self.stock_field],
                tight=True,
                spacing=12,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: self._close_dialog()),
                ft.FilledButton("Guardar", on_click=save),
            ],
        )

        header = ft.Row(
            [
                ft.OutlinedButton("← Voltar à Home", on_click=lambda _: self.on_go_home()),
                ft.Text("Produtos", size=24, weight=ft.FontWeight.BOLD, color=TEXT_TITLE),
                ft.Container(expand=True),
                ft.ElevatedButton("Adicionar produto", style=ft.ButtonStyle(bgcolor=PRIMARY, color=ON_PRIMARY), on_click=self._open_new),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        body = ft.ListView(
            [self.table],
            expand=True,
            padding=0,
        )
        empty = ft.Container(
            content=ft.Column(
                [
                    ft.Text("📦", size=48),
                    ft.Text("Nenhum produto. Adicione o primeiro.", size=16, color=TEXT_MUTED),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            ),
            alignment=ft.Alignment.CENTER,
            expand=True,
        )
        self.table_container = ft.Container(content=self.table if self.products else empty, expand=True)

        layout = ft.Container(
            content=ft.Column(
                [
                    header,
                    ft.Divider(height=1, color=CARD_BORDER),
                    ft.Container(height=16),
                    ft.Container(
                        content=self.table_container,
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

    def _snack(self, msg: str, success: bool):
        self.page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=PRIMARY if success else ERROR)
        self.page.snack_bar.open = True

    def _close_dialog(self):
        self.dialog.open = False
        try:
            if self.dialog in self.page.overlay:
                self.page.overlay.remove(self.dialog)
        except (ValueError, AttributeError):
            pass
        self.page.update()

    def _open_new(self, _):
        self._editing_id = None
        self.name_field.value = ""
        self.price_field.value = ""
        self.stock_field.value = ""
        self.page.overlay.append(self.dialog)
        self.dialog.open = True
        self.page.update()

    def _open_edit(self, e):
        p = e.control.data
        self._editing_id = p.get("id")
        self.name_field.value = p.get("name") or ""
        self.price_field.value = str(p.get("price") or "")
        self.stock_field.value = str(p.get("stock") or "")
        self.page.overlay.append(self.dialog)
        self.dialog.open = True
        self.page.update()

    async def refresh(self):
        self.products = await self.api.get_products()
        if hasattr(self, "_update_rows"):
            self._update_rows()
        if hasattr(self, "table_container"):
            self.table_container.content = self.table if self.products else ft.Container(
                content=ft.Column(
                    [
                        ft.Text("📦", size=48),
                        ft.Text("Nenhum produto.", size=16, color=TEXT_MUTED),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=12,
                ),
                alignment=ft.Alignment.CENTER,
                expand=True,
            )
        self.page.update()
