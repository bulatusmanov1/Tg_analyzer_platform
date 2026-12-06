import flet as ft

from context import Account
from views.ui import NAVY, card, muted, report_error


class ProfilePanel(ft.Container):
    """
    Маленькая панель над круглой кнопкой профиля: кто вошёл, переход в профиль, выход
    """

    def __init__(self, page: ft.Page, user: dict, account: Account, on_close):
        super().__init__()
        self.app_page = page
        self.account = account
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
        try:
            self.account.logout(self.app_page)
        except Exception as error:
            report_error(self.app_page, error)
            return
        self.app_page.go("/login")
