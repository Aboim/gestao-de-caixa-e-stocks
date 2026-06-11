"""
Vista de login para acesso à área de administração.
"""
import flet as ft
from client import StockSystemAPI
from theme import PADDING_PAGE, RADIUS, PRIMARY, ON_PRIMARY, CARD_BG, CARD_BORDER, TEXT_TITLE, TEXT_MUTED, ERROR


class LoginView:
    def __init__(self, page: ft.Page, api: StockSystemAPI, on_success=None, on_cancel=None):
        self.page = page
        self.api = api
        self.on_success = on_success or (lambda: None)
        self.on_cancel = on_cancel or (lambda: None)
        self.controls = []

    def __await__(self):
        return self._build_async().__await__()

    async def _build_async(self):
        self.user_field = ft.TextField(
            label="Utilizador",
            border=ft.InputBorder.OUTLINE,
            autofocus=True,
        )
        self.pass_field = ft.TextField(
            label="Palavra-passe",
            border=ft.InputBorder.OUTLINE,
            password=True,
            can_reveal_password=True,
        )
        self.error_text = ft.Text("", size=13, color=ERROR, visible=False)

        async def do_login(_):
            user = (self.user_field.value or "").strip()
            pwd = (self.pass_field.value or "")
            if not user or not pwd:
                self._show_error("Preencha utilizador e palavra-passe.")
                return
            success = await self.api.login(user, pwd)
            if success:
                self.error_text.visible = False
                self.error_text.update()
                self.on_success()
            else:
                self._show_error("Utilizador ou palavra-passe incorretos.")

        def do_cancel(_):
            self.on_cancel()

        form_column = ft.Column(
            [
                ft.Text("Área de administração", size=22, weight=ft.FontWeight.BOLD, color=TEXT_TITLE),
                ft.Text("Inicie sessão para continuar", size=14, color=TEXT_MUTED),
                ft.Container(height=28),
                self.user_field,
                ft.Container(height=20),
                self.pass_field,
                ft.Container(height=12),
                self.error_text,
                ft.Container(height=28),
                ft.Row(
                    [
                        ft.OutlinedButton("Cancelar", on_click=do_cancel),
                        ft.ElevatedButton(
                            "Entrar",
                            style=ft.ButtonStyle(bgcolor=PRIMARY, color=ON_PRIMARY),
                            on_click=lambda e: self.page.run_task(do_login, e),
                        ),
                    ],
                    spacing=12,
                    alignment=ft.MainAxisAlignment.END,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            spacing=0,
        )
        content = ft.Container(
            content=form_column,
            width=380,
            padding=36,
            bgcolor=CARD_BG,
            border=ft.Border.all(1, CARD_BORDER),
            border_radius=RADIUS,
        )
        layout = ft.Container(
            content=ft.Column(
                [
                    ft.Container(height=40),
                    ft.Row(
                        [ft.Container(expand=True), content, ft.Container(expand=True)],
                        alignment=ft.MainAxisAlignment.CENTER,
                    ),
                    ft.Container(expand=True),
                ],
                expand=True,
            ),
            padding=48,
            expand=True,
        )
        self.controls = [layout]
        return self

    def _show_error(self, msg: str):
        self.error_text.value = msg
        self.error_text.visible = True
        self.error_text.update()
