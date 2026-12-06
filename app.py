import os
import secrets
import sys

REQUIRED_FILES = ["config.py", "database.py", "filters.py", "main.py", "tg_import.py", "init_db.py"]
here = os.path.dirname(os.path.abspath(__file__))
missing = [name for name in REQUIRED_FILES if not os.path.exists(os.path.join(here, name))]
if missing:
    sys.exit(f"В папке {here} не хватает файлов проекта: {', '.join(missing)}.\n"
             "Положите app.py и остальные новые файлы в ту же папку, где лежат config.py и main.py.")
os.chdir(here)  # база и uploads ищутся относительно папки проекта

import flet as ft

import context
from views.dashboard_view import DashboardView
from views.login_view import LoginView
from views.ui import PAPER, TEAL


def main(page: ft.Page):
    page.title = "TG Radar"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.theme = ft.Theme(color_scheme_seed=TEAL)
    page.bgcolor = PAPER
    page.padding = 0

    def route_change(e):
        user_id = page.client_storage.get("user_id")
        user = context.users.get(user_id) if user_id else None
        route = page.route
        if user is None:
            page.client_storage.remove("user_id")
            if route != "/login":
                page.go("/login")
                return
        elif route in ("/", "/login", ""):
            page.go("/dashboard/radar")
            return

        page.views.clear()
        view = LoginView(page) if user is None else DashboardView(page, user)
        page.views.append(ft.View(route, [view], padding=0, bgcolor=PAPER))
        page.update()

    page.on_route_change = route_change
    page.go(page.route)


if __name__ == "__main__":
    os.makedirs(context.UPLOAD_DIR, exist_ok=True)
    # ключ подписывает ссылки загрузки файлов; без него Flet не даёт загружать (можно задать свой через FLET_SECRET_KEY)
    os.environ.setdefault("FLET_SECRET_KEY", secrets.token_hex(32))
    # python app.py            — в браузере (http://localhost:8550)
    # python app.py --desktop  — в отдельном окне
    view = ft.AppView.FLET_APP if "--desktop" in sys.argv else ft.AppView.WEB_BROWSER
    ft.app(target=main, view=view, port=8550, upload_dir=context.UPLOAD_DIR)