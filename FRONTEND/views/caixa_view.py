"""
Vista Caixa: simula uma caixa de supermercado.
Produtos em grelha com imagens associadas ao nome, carrinho e registo de venda ligado ao backend.
"""
import unicodedata
import flet as ft
from client import StockSystemAPI
from theme import PADDING_PAGE, RADIUS, PRIMARY, ON_PRIMARY, CARD_BG, CARD_BORDER, TEXT_TITLE, TEXT_MUTED, ERROR

# Imagens por palavra-chave no nome do produto (URLs estáveis, domínio público/CC0)
# A correspondência usa nome normalizado (sem acentos), para funcionar com "Maçã", "Mação", "Pera", etc.
def _normalize(s: str) -> str:
    """Remove acentos e converte para minúsculas para comparação."""
    if not s:
        return ""
    s = s.lower().strip()
    return "".join(c for c in unicodedata.normalize("NFD", s) if unicodedata.category(c) != "Mn")

# Ordem importa: a primeira lista que coincidir define a imagem (todas as palavras em forma normalizada)
PRODUCT_IMAGE_MAP = [
    ("macao", "maca", "fuji", "apple", "macas"),  # maçã
    ("pera", "rocha", "pear", "peras"),  # pera
    ("banana", "bananas"),  # banana
    ("tomate", "cherry", "tomates"),  # tomate
    ("leite", "milk", "leites"),  # leite
    ("queijo", "flamengo", "cheese", "queijos"),  # queijo
    ("carcaca", "carcacas", "pao", "paes", "bread", "broa", "pao", "bola", "baguete"),  # pão
    ("peito", "peru", "turkey", "ave", "peru"),  # peru
    ("carne", "novilho", "beef", "veal", "bife", "carnes"),  # carne
    ("arroz", "agulha", "rice", "arroz"),  # arroz
]
# URLs: maçã, pera, banana, tomate, leite, queijo, pão, peru, carne, arroz (Wikimedia Commons)
PRODUCT_IMAGE_URLS = [
    "https://upload.wikimedia.org/wikipedia/commons/thumb/1/15/Red_Apple.jpg/200px-Red_Apple.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/thumb/4/4e/Comice_pear.jpg/200px-Comice_pear.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/thumb/8/8a/Banana-Single.jpg/200px-Banana-Single.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6e/Tomato_je.jpg/200px-Tomato_je.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/thumb/2/2e/Milk_glass.jpg/200px-Milk_glass.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/Cheese_Straws.jpg/200px-Cheese_Straws.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/thumb/c/c7/Korb_mit_Br%C3%B6tchen.JPG/200px-Korb_mit_Br%C3%B6tchen.JPG",
    "https://upload.wikimedia.org/wikipedia/commons/thumb/5/5e/Turkey_%28bird%29.jpg/200px-Turkey_%28bird%29.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/thumb/3/3e/Stroganoff_Beef.jpg/200px-Stroganoff_Beef.jpg",
    "https://upload.wikimedia.org/wikipedia/commons/thumb/2/2e/White_rice.jpg/200px-White_rice.jpg",
]
DEFAULT_PRODUCT_IMAGE = "https://upload.wikimedia.org/wikipedia/commons/thumb/6/6d/Good_Food_Display_-_NCI_Visuals_Online.jpg/200px-Good_Food_Display_-_NCI_Visuals_Online.jpg"


def product_image_url(product_name: str, product_id: int) -> str:
    """Devolve URL de imagem conforme o nome do produto (normalizado: sem acentos)."""
    if not product_name:
        return DEFAULT_PRODUCT_IMAGE
    name_normalized = _normalize(product_name)
    for i, keywords in enumerate(PRODUCT_IMAGE_MAP):
        if i >= len(PRODUCT_IMAGE_URLS):
            break
        for kw in keywords:
            if kw in name_normalized:
                return PRODUCT_IMAGE_URLS[i]
    return DEFAULT_PRODUCT_IMAGE


class CaixaView:
    def __init__(self, page: ft.Page, api: StockSystemAPI, on_navigate=None, on_go_home=None):
        self.page = page
        self.api = api
        self.on_navigate = on_navigate
        self.on_go_home = on_go_home or (lambda: None)
        self.controls = []
        self.cart = []  # list of {"product": dict, "quantity": int}

    def __await__(self):
        return self._build_async().__await__()

    def _build_product_card(self, p: dict):
        pid = p.get("id") or 0
        name = (p.get("name") or "")[:30]
        price = p.get("price") or 0
        stock = p.get("stock") or 0

        def add_to_cart(_):
            if stock < 1:
                self._snack("Sem stock.", False)
                return
            for item in self.cart:
                if item["product"].get("id") == pid:
                    if item["quantity"] >= stock:
                        self._snack("Quantidade máxima em stock.", False)
                        return
                    item["quantity"] += 1
                    self._refresh_cart_display()
                    return
            self.cart.append({"product": p, "quantity": 1})
            self._refresh_cart_display()

        img = ft.Container(
            content=ft.Image(
                src=product_image_url(name, pid),
                fit=ft.BoxFit.COVER,
                width=140,
                height=140,
                error_content=ft.Container(
                    content=ft.Text(name[:1].upper() if name else "?", size=48, color=TEXT_MUTED),
                    alignment=ft.Alignment.CENTER,
                    width=140,
                    height=140,
                    bgcolor=CARD_BORDER,
                ),
            ),
            border_radius=ft.BorderRadius(RADIUS, RADIUS, 0, 0),
            clip_behavior=ft.ClipBehavior.HARD_EDGE,
        )
        card_content = ft.Container(
            content=ft.Column(
                [
                    img,
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Text(name, size=14, weight=ft.FontWeight.W_500, color=TEXT_TITLE, no_wrap=True, overflow=ft.TextOverflow.ELLIPSIS),
                                ft.Text(f"€{price:.2f}", size=16, weight=ft.FontWeight.BOLD, color=PRIMARY),
                                ft.Text(f"Stock: {stock}", size=12, color=TEXT_MUTED),
                                ft.Container(
                                    content=ft.Text("Adicionar (+1)", size=14, weight=ft.FontWeight.W_500, color=ON_PRIMARY),
                                    alignment=ft.Alignment.CENTER,
                                    bgcolor=PRIMARY,
                                    padding=ft.Padding(left=16, top=10, right=16, bottom=10),
                                    border_radius=RADIUS,
                                ),
                            ],
                            spacing=4,
                            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        ),
                        padding=12,
                    ),
                ],
                spacing=0,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            width=180,
            bgcolor=CARD_BG,
            border=ft.Border.all(1, CARD_BORDER),
            border_radius=RADIUS,
        )
        return ft.GestureDetector(
            content=card_content,
            on_tap=lambda e, add=add_to_cart: add(e),
        )

    def _rebuild_products_grid(self):
        self.products_grid_ref.controls = [self._build_product_card(p) for p in self.products]
        self.products_grid_ref.update()

    async def _build_async(self):
        self.products = await self.api.get_products(0, 200)
        self.cart = []

        # Grelha de produtos com imagem, nome, preço e botão adicionar
        self.products_grid_ref = ft.GridView(
            [self._build_product_card(p) for p in self.products],
            runs_count=4,
            max_extent=200,
            spacing=16,
            run_spacing=16,
            expand=True,
        )

        # Área do carrinho
        self.cart_column = ft.Column([ft.Text("Carrinho vazio.", size=14, color=TEXT_MUTED)], scroll=ft.ScrollMode.AUTO, expand=True)
        self.cart_total = ft.Text("Total: €0.00", size=18, weight=ft.FontWeight.BOLD, color=TEXT_TITLE)

        async def register_sale(_):
            if not self.cart:
                self._snack("Carrinho vazio.", False)
                return
            total = sum((item["product"].get("price") or 0) * item["quantity"] for item in self.cart)
            lines = [
                {"product_id": item["product"].get("id"), "quantity": item["quantity"]}
                for item in self.cart
            ]
            result = await self.api.create_sale_transaction(lines)
            if result is None:
                self._snack("Erro ao registar venda.", False)
                return
            self.cart.clear()
            self._refresh_cart_display()
            self._snack(f"Total: €{total:.2f} — Uma venda registada ({len(lines)} artigos). Base de dados atualizada.", True)
            await self._refresh_products()

        cart_panel = ft.Container(
            content=ft.Column(
                [
                    ft.Text("Carrinho", size=18, weight=ft.FontWeight.BOLD, color=TEXT_TITLE),
                    ft.Divider(height=1, color=CARD_BORDER),
                    self.cart_column,
                    ft.Divider(height=1, color=CARD_BORDER),
                    self.cart_total,
                    ft.Container(height=8),
                    ft.Row(
                        [
                            ft.TextButton("Limpar", on_click=self._clear_cart),
                            ft.ElevatedButton(
                                "Registar venda",
                                style=ft.ButtonStyle(bgcolor=PRIMARY, color=ON_PRIMARY),
                                on_click=lambda e: self.page.run_task(register_sale, e),
                            ),
                        ],
                        spacing=8,
                    ),
                ],
                spacing=12,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            width=280,
            padding=16,
            bgcolor=CARD_BG,
            border=ft.Border(left=ft.BorderSide(1, CARD_BORDER)),
        )

        header = ft.Row(
            [
                ft.OutlinedButton("Administração", on_click=lambda _: self.on_go_home()),
                ft.Text("Caixa (Supermercado)", size=24, weight=ft.FontWeight.BOLD, color=TEXT_TITLE),
                ft.Container(expand=True),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        content_row = ft.Row(
            [
                ft.Container(content=self.products_grid_ref, expand=True, padding=PADDING_PAGE),
                cart_panel,
            ],
            expand=True,
            spacing=0,
        )

        layout = ft.Container(
            content=ft.Column(
                [
                    header,
                    ft.Divider(height=1, color=CARD_BORDER),
                    content_row,
                ],
                expand=True,
            ),
            expand=True,
        )
        self.controls = [layout]
        self._refresh_cart_display()
        return self

    def _snack(self, msg: str, success: bool):
        self.page.snack_bar = ft.SnackBar(ft.Text(msg), bgcolor=PRIMARY if success else ERROR)
        self.page.snack_bar.open = True
        self.page.update()

    def _clear_cart(self, _):
        self.cart.clear()
        self._refresh_cart_display()

    def _refresh_cart_display(self):
        self.cart_column.controls.clear()
        if not self.cart:
            self.cart_column.controls.append(ft.Text("Carrinho vazio.", size=14, color=TEXT_MUTED))
            self.cart_total.value = "Total: €0.00"
        else:
            total = 0.0
            for item in self.cart:
                p = item["product"]
                qty = item["quantity"]
                price = p.get("price") or 0
                subtotal = price * qty
                total += subtotal
                name = (p.get("name") or "")[:20]
                self.cart_column.controls.append(
                    ft.Row(
                        [
                            ft.Text(f"{name} x{qty}", size=13, color=TEXT_TITLE, expand=True),
                            ft.Text(f"€{subtotal:.2f}", size=13, color=TEXT_MUTED),
                        ],
                        spacing=8,
                    )
                )
            self.cart_total.value = f"Total: €{total:.2f}"
        self.page.update()

    async def _refresh_products(self):
        self.products = await self.api.get_products(0, 200)
        self._rebuild_products_grid()
