import flet as ft

import context
from views.ui import NAVY, card, muted


class ProfilePanel(ft.Container):
    """
    Маленькая панель над круглой кнопкой профиля: кто вошёл, переход в профиль, выход
    """

    def __init__(self, page: ft.Page, user: dict, on_close):
        super().__init__()
        self.app_page = page
        self.on_close_panel = on_close
        self.width = 250
        self.content = card(ft.Column([
            ft.Text(user["display_name"] or user["login"], size=15, weight=ft.FontWeight.W_600, color=NAVY),
            muted(f"@{user['login']}", 13),
            ft.Divider(height=8),
            ft.TextButton("Открыть профиль", icon="person_outline", on_click=self.open_profile),
            ft.TextButton("Выйти", icon="logout", on_click=self.logout),
        ], spacing=2, tight=True), padding=14)

    def open_profile(self, e):
        self.on_close_panel()
        self.app_page.go("/dashboard/profile")

    def logout(self, e):
        self.app_page.client_storage.remove("user_id")
        self.app_page.go("/login")
