import flet as ft
from client import StockSystemAPI
from theme import PADDING_PAGE, RADIUS, PRIMARY, ON_PRIMARY, CARD_BG, CARD_BORDER, TEXT_TITLE, TEXT_MUTED, ERROR


def _group_sales_by_transaction(sales: list) -> dict:
    """Agrupa por transação. Chaves: 't-{id}' para transações, 'legacy-{id}' para vendas antigas (uma linha)."""
    groups = {}
    for s in sales:
        if (s.get("quantity") or 0) <= 0:
            continue
        raw = s.get("transaction_id")
        if raw is not None:
            tid = f"t-{raw}"
        else:
            tid = f"legacy-{s.get('id')}"
        if tid not in groups:
            groups[tid] = []
        groups[tid].append(s)
    return groups


class ReturnsView:
    def __init__(self, page: ft.Page, api: StockSystemAPI, on_navigate=None, on_go_home=None):
        self.page = page
        self.api = api
        self.on_navigate = on_navigate
        self.on_go_home = on_go_home or (lambda: None)
        self.controls = []
        self._product_names = {}
        self._transactions = {}  # tid -> list of sale lines
        self._return_qty_fields = {}  # sale line id -> TextField

    def __await__(self):
        return self._build_async().__await__()

    def _product_name(self, pid) -> str:
        return self._product_names.get(pid, f"#{pid}")

    async def _build_async(self):
        self.returns = await self.api.get_returns(0, 500)
        self.sales = await self.api.get_sales(0, 500)
        products = await self.api.get_products(0, 500)
        self._product_names = {p.get("id"): (p.get("name") or "") for p in products if p.get("id") is not None}
        self._transactions = _group_sales_by_transaction(self.sales)

        self.table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("ID", weight=ft.FontWeight.W_600)),
                ft.DataColumn(ft.Text("Venda (linha)", weight=ft.FontWeight.W_600)),
                ft.DataColumn(ft.Text("Produto", weight=ft.FontWeight.W_600)),
                ft.DataColumn(ft.Text("Qtd", weight=ft.FontWeight.W_600)),
                ft.DataColumn(ft.Text("Motivo", weight=ft.FontWeight.W_600)),
            ],
            rows=[],
            border=ft.Border.all(1, CARD_BORDER),
            border_radius=RADIUS,
            heading_row_color="#2C2C2C",
            horizontal_lines=ft.BorderSide(1, CARD_BORDER),
        )
        self._update_table_rows()

        self.sale_dropdown = ft.Dropdown(
            label="Venda",
            options=self._transaction_dropdown_options(),
            border=ft.InputBorder.OUTLINE,
        )
        try:
            self.sale_dropdown.on_change = self._on_transaction_selected
        except Exception:
            pass
        self.btn_carregar_itens = ft.OutlinedButton(
            "Carregar itens desta venda",
            on_click=lambda _: self._fill_lines_for_selected_transaction(),
        )
        self.reason_field = ft.TextField(label="Motivo (obrigatório)", border=ft.InputBorder.OUTLINE)
        self.lines_container = ft.Column([], scroll=ft.ScrollMode.AUTO, tight=True)
        self.dialog_content = ft.Column(
            [
                ft.Row(
                    [self.sale_dropdown, self.btn_carregar_itens],
                    alignment=ft.MainAxisAlignment.START,
                    spacing=12,
                ),
                ft.Container(height=12),
                ft.Text("Itens da venda selecionada – indique a quantidade a devolver por linha:", size=13, color=TEXT_MUTED),
                ft.Container(height=8),
                self.lines_container,
                ft.Container(height=16),
                self.reason_field,
            ],
            tight=True,
            spacing=4,
            scroll=ft.ScrollMode.AUTO,
        )

        async def save(_):
            reason = (self.reason_field.value or "").strip()
            if not reason:
                self._snack("Indique o motivo da devolução.", False)
                return
            lines = self._get_selected_transaction_lines()
            if not lines:
                self._snack("Selecione uma venda.", False)
                return
            to_return = []
            for line in lines:
                fid = line.get("id")
                if fid is None:
                    continue
                field = self._return_qty_fields.get(fid)
                if not field:
                    continue
                try:
                    q = int(field.value or 0)
                except ValueError:
                    q = 0
                if q <= 0:
                    continue
                sold = line.get("quantity") or 0
                if q > sold:
                    self._snack(f"Quantidade a devolver não pode exceder {sold} ({self._product_name(line.get('product_id'))}).", False)
                    return
                to_return.append((line, q))
            if not to_return:
                self._snack("Indique a quantidade a devolver em pelo menos um item.", False)
                return
            for line, qty in to_return:
                result = await self.api.create_return({
                    "sale_id": line.get("id"),
                    "product_id": line.get("product_id"),
                    "quantity": qty,
                    "reason": reason,
                })
                if result is None:
                    self._snack(f"Erro ao devolver {self._product_name(line.get('product_id'))}.", False)
                    await self.refresh()
                    return
            self._close_dialog()
            self._snack("Devolução(ões) registada(s).", True)
            await self.refresh()

        self.dialog = ft.AlertDialog(
            title=ft.Text("Nova devolução"),
            content=ft.Container(
                content=self.dialog_content,
                width=420,
                height=480,
            ),
            actions=[
                ft.TextButton("Cancelar", on_click=lambda _: self._close_dialog()),
                ft.FilledButton("Registar", on_click=save),
            ],
        )

        header = ft.Row(
            [
                ft.OutlinedButton("← Voltar à Home", on_click=lambda _: self.on_go_home()),
                ft.Text("Devoluções", size=24, weight=ft.FontWeight.BOLD, color=TEXT_TITLE),
                ft.Container(expand=True),
                ft.ElevatedButton(
                    "Nova devolução",
                    style=ft.ButtonStyle(bgcolor=PRIMARY, color=ON_PRIMARY),
                    on_click=self._open_dialog,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        empty = ft.Container(
            content=ft.Column(
                [
                    ft.Text("↩", size=48),
                    ft.Text("Nenhuma devolução. Registe a primeira.", size=16, color=TEXT_MUTED),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=12,
            ),
            alignment=ft.Alignment.CENTER,
            expand=True,
        )
        self.table_container = ft.Container(
            content=self.table if self.returns else empty,
            expand=True,
        )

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

    def _transaction_dropdown_options(self):
        opts = []
        for tid, lines in sorted(self._transactions.items(), key=lambda x: max(s.get("id") or 0 for s in x[1]), reverse=True):
            n = len(lines)
            if tid.startswith("legacy-"):
                label = f"Venda linha {lines[0].get('id')} ({n} artigo)"
            else:
                num = tid.replace("t-", "") if isinstance(tid, str) else tid
                label = f"Venda #{num} ({n} artigo{'s' if n != 1 else ''})"
            opts.append(ft.dropdown.Option(tid, label))
        return opts

    def _on_transaction_selected(self, e):
        if e and getattr(e, "control", None) is not None:
            self.sale_dropdown.value = e.control.value
        self._fill_lines_for_selected_transaction()

    def _get_selected_transaction_lines(self):
        tid = self.sale_dropdown.value
        if not tid:
            return None
        key = str(tid).strip()
        if key in self._transactions:
            return list(self._transactions[key])
        return None

    def _fill_lines_for_selected_transaction(self):
        self._return_qty_fields.clear()
        self.lines_container.controls.clear()
        lines = self._get_selected_transaction_lines()
        if not lines:
            if self.sale_dropdown.value:
                self._snack("Selecione uma venda e clique em 'Carregar itens desta venda'.", False)
            return
        for line in lines:
            pid = line.get("product_id")
            qty_sold = line.get("quantity") or 0
            tf = ft.TextField(
                value="0",
                width=90,
                keyboard_type=ft.KeyboardType.NUMBER,
                hint_text=f"máx. {qty_sold}",
                data=line.get("id"),
            )
            self._return_qty_fields[line.get("id")] = tf
            self.lines_container.controls.append(
                ft.Container(
                    content=ft.Row(
                        [
                            ft.Text(self._product_name(pid), size=13, color=TEXT_TITLE, expand=True, no_wrap=False),
                            ft.Text(f"Vendidos: {qty_sold}", size=12, color=TEXT_MUTED),
                            tf,
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=12,
                    ),
                    padding=ft.Padding(top=6, bottom=6, left=0, right=0),
                    border=ft.Border(bottom=ft.BorderSide(1, CARD_BORDER)),
                )
            )
        self.page.update()

    def _update_table_rows(self):
        self.table.rows.clear()
        for r in self.returns:
            self.table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(r.get("id")), size=13)),
                        ft.DataCell(ft.Text(str(r.get("sale_id")), size=13)),
                        ft.DataCell(ft.Text(self._product_name(r.get("product_id")), size=13)),
                        ft.DataCell(ft.Text(str(r.get("quantity")), size=13)),
                        ft.DataCell(ft.Text(r.get("reason") or "", size=13)),
                    ]
                )
            )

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
        self.sale_dropdown.options = self._transaction_dropdown_options()
        if self.sale_dropdown.options:
            first_tid = next(
                iter(
                    sorted(
                        self._transactions.keys(),
                        key=lambda k: max(s.get("id") or 0 for s in self._transactions[k]),
                        reverse=True,
                    )
                ),
                None,
            )
            self.sale_dropdown.value = str(first_tid) if first_tid is not None else None
            self._fill_lines_for_selected_transaction()
        else:
            self.sale_dropdown.value = None
            self.lines_container.controls.clear()
            self._return_qty_fields.clear()
        self.reason_field.value = ""
        self.page.overlay.append(self.dialog)
        self.dialog.open = True
        self.page.update()

    async def refresh(self):
        self.returns = await self.api.get_returns(0, 500)
        self.sales = await self.api.get_sales(0, 500)
        products = await self.api.get_products(0, 500)
        self._product_names = {p.get("id"): (p.get("name") or "") for p in products if p.get("id") is not None}
        self._transactions = _group_sales_by_transaction(self.sales)
        self._update_table_rows()
        if not self.returns:
            self.table_container.content = ft.Container(
                content=ft.Column(
                    [
                        ft.Text("↩", size=48),
                        ft.Text("Nenhuma devolução.", size=16, color=TEXT_MUTED),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=12,
                ),
                alignment=ft.Alignment.CENTER,
                expand=True,
            )
        else:
            self.table_container.content = self.table
        self.page.update()
