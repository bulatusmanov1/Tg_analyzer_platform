import os
from datetime import datetime

import flet as ft

import config
import context
from views import ui
from views.ui import card, muted, snack, title


class ProfileView(ft.Column):
    """
    Профиль: общая информация, смена пароля, api_id/api_hash (необязательно) и загрузка экспорта Telegram
    """

    def __init__(self, page: ft.Page):
        super().__init__(spacing=14, expand=True, scroll=ft.ScrollMode.AUTO)
        self.app_page = page
        self.user = context.users.get(page.client_storage.get("user_id"))
        self.importing = False

        # ---- загрузка экспорта ----
        self.picker = ft.FilePicker(on_result=self.on_pick, on_upload=self.on_upload)
        self.picker.data = "import_picker"
        for control in list(page.overlay):
            if getattr(control, "data", None) == "import_picker":
                page.overlay.remove(control)
        page.overlay.append(self.picker)

        self.status = ft.Text(self.totals_text(), size=13, color=ui.MUTED)
        self.spinner = ft.ProgressRing(width=20, height=20, visible=False)
        self.log = ft.Text("", size=12, selectable=True, font_family="Consolas, monospace", color=ui.NAVY)
        self.open_radar = ft.FilledButton("Открыть радар", visible=False,
                                          on_click=lambda e: page.go("/dashboard/radar"))

        # ---- api ----
        self.api_id = ft.TextField(label="api_id", value=self.user["api_id"] or "", width=220, dense=True,
                                   keyboard_type=ft.KeyboardType.NUMBER)
        self.api_hash = ft.TextField(label="api_hash", value=self.user["api_hash"] or "", width=320, dense=True,
                                     password=True, can_reveal_password=True)

        # ---- пароль ----
        self.old_password = ft.TextField(label="Текущий пароль", password=True, can_reveal_password=True,
                                         width=220, dense=True)
        self.new_password = ft.TextField(label="Новый пароль", password=True, can_reveal_password=True,
                                         width=220, dense=True)

        created = datetime.strptime(self.user["created_at"], config.DATETIME_FORMAT).strftime("%d.%m.%Y, %H:%M")
        self.controls = [
            title("Профиль"),
            card(ft.Column([
                self.info_row("Имя", self.user["display_name"]),
                self.info_row("Логин", self.user["login"]),
                self.info_row("Пароль", "••••••••"),
                self.info_row("Дата регистрации", created),
                ft.Row([self.old_password, self.new_password,
                        ft.OutlinedButton("Сменить пароль", on_click=self.change_password)],
                       spacing=10, wrap=True),
            ], spacing=8)),
            self.appearance_card(),
            card(ft.Column([
                ft.Text("Данные для анализа", size=16, weight=ft.FontWeight.W_600, color=ui.NAVY),
                muted("Загрузите result.json из Telegram Desktop: меню чата → «Экспорт истории чата» → "
                      "формат «Машиночитаемый JSON». Повторная загрузка дублей не создаёт.", 13),
                ft.Row([ft.FilledButton("Выбрать result.json", icon="upload_file", on_click=self.pick),
                        self.spinner, self.open_radar], spacing=12),
                self.status, self.log,
            ], spacing=10)),
            card(ft.Column([
                ft.Text("Telegram API (необязательно)", size=16, weight=ft.FontWeight.W_600, color=ui.NAVY),
                muted("Сейчас приложение работает с экспортом чата, ключи не нужны. Они понадобятся для "
                      "подключения к аккаунту напрямую. Получить их можно на my.telegram.org. "
                      "Значения хранятся в локальной базе без шифрования.", 13),
                ft.Row([self.api_id, self.api_hash, ft.OutlinedButton("Сохранить", on_click=self.save_api)],
                       spacing=10, wrap=True),
            ], spacing=10)),
        ]

    def appearance_card(self) -> ft.Control:
        """
        Выбор темы: светлая, тёмная или как в системе, и цвет акцента. Выбор запоминается в браузере
        """
        mode, accent = ui.saved_theme(self.app_page)
        modes = ft.SegmentedButton(
            selected={mode}, allow_empty_selection=False,
            segments=[ft.Segment(value=key, label=ft.Text(label)) for key, label in ui.THEME_MODES.items()],
            on_change=lambda e: ui.set_theme(self.app_page, mode=next(iter(e.control.selected))))
        swatches = ft.Row([
            ft.Container(width=34, height=34, border_radius=17, bgcolor=colors[1 if ui.is_dark(self.app_page) else 0],
                         tooltip=label, ink=True,
                         border=ft.border.all(3, ui.NAVY) if key == accent else ft.border.all(1, ui.LINE),
                         on_click=lambda e, k=key: ui.set_theme(self.app_page, accent=k))
            for key, (label, *colors) in ui.ACCENTS.items()], spacing=10)
        return card(ft.Column([
            ft.Text("Оформление", size=16, weight=ft.FontWeight.W_600, color=ui.NAVY),
            muted("Тема и цвет акцента запоминаются в этом браузере. Режим «Как в системе» берёт тему "
                  "операционной системы при открытии страницы.", 13),
            ft.Row([muted("Тема", 13), modes], spacing=14, wrap=True, vertical_alignment=ft.CrossAxisAlignment.CENTER),
            ft.Row([muted("Акцент", 13), swatches], spacing=14, vertical_alignment=ft.CrossAxisAlignment.CENTER),
        ], spacing=12))

    def info_row(self, label: str, value: str) -> ft.Row:
        return ft.Row([ft.Container(muted(label, 13), width=150), ft.Text(value, size=14, color=ui.NAVY)])

    def totals_text(self) -> str:
        totals = context.radar.totals()
        if totals is None:
            return "В базе пока нет сообщений"
        return (f"В базе {totals['messages']} сообщений из {totals['chats']} чат(ов), "
                f"с {totals['first']} по {totals['last']}")

    # ---------- пароль и api ----------
    def change_password(self, e):
        error = context.users.change_password(self.user["id"], self.old_password.value or "",
                                              self.new_password.value or "")
        snack(self.app_page, error or "Пароль изменён", error=bool(error))
        if not error:
            self.old_password.value = self.new_password.value = ""
            self.update()

    def save_api(self, e):
        api_id = (self.api_id.value or "").strip()
        if api_id and not api_id.isdigit():
            snack(self.app_page, "api_id — это число", error=True)
            return
        context.users.save_api(self.user["id"], api_id, self.api_hash.value or "")
        snack(self.app_page, "Сохранено")

    # ---------- импорт ----------
    def pick(self, e):
        self.picker.pick_files(dialog_title="Экспорт Telegram (result.json)", allow_multiple=False,
                               allowed_extensions=["json"])

    def on_pick(self, e: ft.FilePickerResultEvent):
        if not e.files or self.importing:
            return
        file = e.files[0]
        if not self.app_page.web and file.path:
            self.run_import(file.path, delete_after=False)
            return
        self.importing = True
        self.set_busy(True, f"Загрузка {file.name}…")
        url = self.app_page.get_upload_url(file.name, 600)
        self.picker.upload([ft.FilePickerUploadFile(file.name, upload_url=url)])

    def on_upload(self, e: ft.FilePickerUploadEvent):
        if e.error:
            self.importing = False
            self.set_busy(False, "")
            snack(self.app_page, f"Не удалось загрузить файл: {e.error}", error=True)
        elif e.progress == 1:
            self.run_import(os.path.join(context.UPLOAD_DIR, e.file_name), delete_after=True)

    def set_busy(self, busy: bool, text: str):
        self.spinner.visible = busy
        if text:
            self.status.value = text
        self.update()

    def run_import(self, path: str, delete_after: bool):
        self.importing = True
        self.set_busy(True, "Импорт и оценка сообщений…")
        try:
            ok, log = context.radar.import_file(path)
        finally:
            if delete_after:
                try:
                    os.remove(path)
                except OSError:
                    pass
            self.importing = False
        self.log.value = log
        self.status.value = self.totals_text()
        self.open_radar.visible = ok
        self.spinner.visible = False
        self.update()
        snack(self.app_page, "Импорт завершён" if ok else "Не удалось импортировать файл", error=not ok)
