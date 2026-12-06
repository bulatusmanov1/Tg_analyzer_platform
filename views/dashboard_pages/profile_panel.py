import flet as ft

import context
from views import ui
from views.ui import card, muted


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
            ft.Text(user["display_name"] or user["login"], size=15, weight=ft.FontWeight.W_600, color=ui.NAVY),
            muted(f"@{user['login']}", 13),
            ft.Divider(height=8),
            ft.TextButton("Открыть профиль", icon="person_outline", on_click=self.open_profile),
            ft.TextButton("Светлая тема" if ui.is_dark(page) else "Тёмная тема",
                          icon="light_mode" if ui.is_dark(page) else "dark_mode", on_click=self.toggle_theme),
            ft.TextButton("Выйти", icon="logout", on_click=self.logout),
        ], spacing=2, tight=True), padding=14)

    def open_profile(self, e):
        self.on_close_panel()
        self.app_page.go("/dashboard/profile")

    def toggle_theme(self, e):
        self.on_close_panel()
        ui.set_theme(self.app_page, mode="light" if ui.is_dark(self.app_page) else "dark")

    def logout(self, e):
        self.app_page.client_storage.remove("user_id")
        self.app_page.go("/login")
