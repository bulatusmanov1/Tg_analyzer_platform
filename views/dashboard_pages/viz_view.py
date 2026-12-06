import flet as ft

from context import Account, SessionExpired
from views.ui import GREEN, RED, card, empty_state, error_state, error_text, is_dark, muted, report_error, title


class VizView(ft.Column):
    """
    Визуализация: четыре графика из команды stats и сравнение последнего дня со средним
    """

    def __init__(self, page: ft.Page, account: Account):
        super().__init__(spacing=14, expand=True, scroll=ft.ScrollMode.AUTO)
        self.app_page = page
        self.account = account
        self.active = False
        self.spinner = ft.ProgressRing(width=28, height=28)
        self.result = ft.Column(spacing=14)
        self.controls = [
            ft.Row([title("Визуализация"), ft.Container(expand=True),
                    ft.IconButton("refresh", tooltip="Обновить графики", on_click=lambda e: self.load())]),
            self.spinner, self.result,
        ]

    def did_mount(self):
        self.active = True
        self.app_page.run_thread(self.load)

    def will_unmount(self):
        self.active = False

    def load(self):
        if not self.active:
            return
        self.spinner.visible = True
        self.update()
        try:
            stats = self.account.radar().stats(dark=is_dark(self.app_page))
            controls = self.render_stats(stats)
        except SessionExpired as error:
            if self.active:
                report_error(self.app_page, error)
            return
        except Exception as error:
            controls = [error_state(error_text(error), lambda e: self.load())]
        if self.active:
            self.result.controls = controls
            self.spinner.visible = False
            self.update()

    def render_stats(self, stats):
        if stats is None:
            return [empty_state("Нет данных для графиков. Сначала загрузите экспорт в профиле.",
                                "Открыть профиль", lambda e: self.app_page.go("/dashboard/profile"))]
        controls = []
        bench = stats["benchmark"]
        if bench:
            diff = bench["diff"]
            word = "больше" if diff > 0 else "меньше"
            controls.append(card(ft.Row([
                ft.Icon("trending_up" if diff > 0 else "trending_down", color=GREEN if diff > 0 else RED),
                ft.Column([
                    ft.Text(f"{bench['day'][5:]}: {bench['count']} сообщений — на {abs(diff)} {word} среднего",
                            size=15, weight=ft.FontWeight.W_600),
                    muted(f"Среднее за остальные дни периода: {bench['average']}", 13)], spacing=2),
            ], spacing=12)))
        controls.append(card(ft.Image(src_base64=stats["png"], fit=ft.ImageFit.CONTAIN), padding=8))
        return controls
