import flet as ft

from context import Account
from views.dashboard_pages.profile_panel import ProfilePanel
from views.dashboard_pages.profile_view import ProfileView
from views.dashboard_pages.radar_view import RadarView
from views.dashboard_pages.stub_views import neural_view, parser_view, reminder_view
from views.dashboard_pages.viz_view import VizView
from views import ui

MENU = [
    ("Радар", "radar", "/dashboard/radar", RadarView),
    ("Нейронка", "auto_awesome", "/dashboard/neural", neural_view),
    ("Парсер", "event_note", "/dashboard/parser", parser_view),
    ("Напоминалка", "notifications_active", "/dashboard/reminder", reminder_view),
    ("Визуализация", "insights", "/dashboard/viz", VizView),
]
OTHER_ROUTES = {"/dashboard/profile": ProfileView}
SIDEBAR_TEXT = "#C9D3E3"


class DashboardView(ft.Stack):
    """
    Рабочая область: слева меню, справа содержимое раздела, внизу слева круглая кнопка профиля
    """

    def __init__(self, page: ft.Page, user: dict, account: Account):
        super().__init__()
        self.app_page = page
        self.user = user
        self.account = account
        self.expand = True
        self.menu_width = 220
        self.active_route = page.route

        self.content_area = ft.Container(content=self.route_to_view(self.active_route), expand=True,
                                         padding=ft.padding.only(left=28, right=28, top=22, bottom=16))
        menu = ft.Container(
            width=self.menu_width, bgcolor=ui.SIDEBAR, padding=ft.padding.only(top=18, left=10, right=10, bottom=76),
            content=ft.Column([
                ft.Text("TG Radar", size=20, weight=ft.FontWeight.W_700, color="white"),
                ft.Container(height=10),
                *[self.menu_button(label, icon, route) for label, icon, route, _ in MENU],
            ], spacing=4),
        )
        main_row = ft.Row([menu, ft.Container(content=self.content_area, expand=True, bgcolor=ui.palette(page)["PAPER"])],
                          expand=True, spacing=0)

        self.profile_panel = ProfilePanel(page, user, account, on_close=self.close_panel)
        self.profile_panel_container = ft.Container(content=self.profile_panel, left=12, bottom=72, visible=False)
        self.profile_button = ft.Container(
            content=ft.CircleAvatar(content=ft.Text(self.initials(), size=14, weight=ft.FontWeight.BOLD,
                                                    color=ui.ON_TEAL), bgcolor=ui.TEAL, radius=22),
            left=12, bottom=12, on_click=self.toggle_panel, tooltip="Профиль", border_radius=24,
        )
        self.dismiss_layer = ft.Container(top=0, left=0, right=0, bottom=0, visible=False,
                                          on_click=lambda e: self.close_panel())
        self.controls = [ft.Container(content=main_row, top=0, left=0, right=0, bottom=0),
                         self.dismiss_layer, self.profile_panel_container, self.profile_button]

    def initials(self) -> str:
        words = (self.user["display_name"] or self.user["login"]).split()
        return "".join(word[0].upper() for word in words[:2]) or "?"

    def menu_button(self, label: str, icon: str, route: str) -> ft.Container:
        active = self.active_route == route
        return ft.Container(
            content=ft.Row([ft.Icon(icon, size=19, color="white" if active else SIDEBAR_TEXT),
                            ft.Text(label, size=14, color="white" if active else SIDEBAR_TEXT,
                                    weight=ft.FontWeight.W_600 if active else ft.FontWeight.W_400)], spacing=12),
            padding=ft.padding.symmetric(horizontal=12, vertical=10), border_radius=6, ink=True,
            bgcolor=ui.palette(self.app_page)["SIDEBAR_ACTIVE"] if active else None,
            border=ft.border.only(left=ft.BorderSide(3, ui.TEAL if active else "transparent")),
            on_click=lambda e: self.app_page.go(route),
        )

    def toggle_panel(self, e):
        if self.profile_panel_container.visible:
            self.close_panel()
        else:
            self.dismiss_layer.visible = self.profile_panel_container.visible = True
            self.update()

    def close_panel(self):
        self.dismiss_layer.visible = self.profile_panel_container.visible = False
        self.update()

    def route_to_view(self, route: str):
        for _, _, menu_route, factory in MENU:
            if route == menu_route:
                return factory(self.app_page, self.account)
        if route in OTHER_ROUTES:
            return OTHER_ROUTES[route](self.app_page, self.account)
        return RadarView(self.app_page, self.account)
