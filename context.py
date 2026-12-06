"""
Общие объекты приложения: доступ к пользователям и к данным радара.
Экраны импортируют их отсюда, а не создают сами.
"""
from app_db import Users
from radar_service import RadarService

users = Users()
radar = RadarService()

UPLOAD_DIR = "uploads"
