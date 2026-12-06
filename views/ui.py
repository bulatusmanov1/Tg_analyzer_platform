import logging
import re
import sqlite3

import flet as ft

from context import SessionExpired
from main import RadarError

NAVY = "#14213D"
PAPER = "#EEF1F4"
SURFACE = "#FFFFFF"
TEAL = "#0E7C86"
AMBER = "#E3A02F"
RED = "#C8423B"
GREEN = "#3E9B6B"
MUTED = "#667085"
LINE = "#D8DEE6"

LEVEL_COLORS = {"past": "#9AA3AF", "urgent": RED, "soon": AMBER, "later": GREEN}
LEVEL_LABELS = {"past": "прошёл", "urgent": "срочно", "soon": "скоро", "later": "позже"}
KIND_LABELS = {"deadline": "дедлайн", "event": "событие"}


def short(text: str, length: int = 160) -> str:
    text = " ".join(str(text or "").split())
    return text if len(text) <= length else text[:length - 1] + "…"


def card(content, padding: int = 16, expand=None, width=None) -> ft.Container:
    return ft.Container(
        content=content, padding=padding, bgcolor=SURFACE, border_radius=10,
        border=ft.border.all(1, LINE), expand=expand, width=width,
    )


def title(text: str, size: int = 22) -> ft.Text:
    return ft.Text(text, size=size, weight=ft.FontWeight.W_600, color=NAVY)


def muted(text: str, size: int = 12) -> ft.Text:
    return ft.Text(text, size=size, color=MUTED)


def snack(page: ft.Page, text: str, error: bool = False):
    page.open(ft.SnackBar(ft.Text(text), bgcolor=RED if error else NAVY))


def error_text(error: Exception) -> str:
    if isinstance(error, RadarError):
        return str(error)
    if isinstance(error, re.error):
        return "Проверьте регулярные выражения в config.py и повторите действие."
    logging.getLogger(__name__).error("TG Radar operation failed", exc_info=error)
    if isinstance(error, sqlite3.Error):
        code = getattr(error, "sqlite_errorcode", 0) & 0xFF
        if code in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED):
            return "База данных занята. Подождите несколько секунд и повторите действие."
        return "Нет доступа к базе данных. Проверьте файл базы и повторите действие."
    return "Не удалось выполнить действие. Повторите попытку."


def report_error(page: ft.Page, error: Exception, show=None):
    if isinstance(error, SessionExpired):
        page.go("/login")
    elif show:
        show(error_text(error))
    else:
        snack(page, error_text(error), error=True)


def error_state(text: str, retry) -> ft.Control:
    return card(ft.Column([ft.Text(text, color=RED), ft.OutlinedButton("Повторить", on_click=retry)]))


def empty_state(text: str, action_text: str = None, on_action=None) -> ft.Control:
    controls = [ft.Text(text, color=MUTED)]
    if action_text:
        controls.append(ft.FilledButton(action_text, on_click=on_action))
    return ft.Container(
        content=ft.Column(controls, spacing=12, horizontal_alignment=ft.CrossAxisAlignment.START),
        padding=ft.padding.symmetric(vertical=24),
    )


def score_badge(score) -> ft.Container:
    return ft.Container(
        content=ft.Text(str(score if score is not None else "–"), size=13, weight=ft.FontWeight.W_700, color="white"),
        width=34, height=34, border_radius=17, alignment=ft.alignment.center,
        bgcolor=TEAL if (score or 0) < 8 else NAVY, tooltip="Баллы важности",
    )


def message_card(msg: dict, on_open) -> ft.Container:
    """
    Одно сообщение: баллы, где и кто написал, текст. Клик открывает подробности (почему оценка такая)
    """
    header = f"{msg['place']}  ·  {msg['sender']}  ·  {msg['date']}"
    return ft.Container(
        content=ft.Row([
            score_badge(msg["score"]),
            ft.Column([
                muted(header),
                ft.Text(short(msg["text"]) or "(без текста)", size=14, color=NAVY),
            ], spacing=3, expand=True),
        ], vertical_alignment=ft.CrossAxisAlignment.START, spacing=12),
        padding=12, bgcolor=SURFACE, border_radius=8, border=ft.border.all(1, LINE),
        on_click=lambda e, ref=msg["id"]: on_open(ref), ink=True,
    )


def message_list(messages: list, empty_text: str, on_open) -> list[ft.Control]:
    if not messages:
        return [empty_state(empty_text)]
    return [message_card(m, on_open) for m in messages]
