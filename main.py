import flet as ft
from ui import LoginPage
from database import init_db

def main(page: ft.Page):
    
    # Инициализация базы данных
    init_db()

    # Настройка страницы
    page.title = "Канцлер"
    #page.vertical_alignment = ft.MainAxisAlignment.CENTER
    #page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.padding = 20

    # Отображение страницы входа
    page.add(LoginPage(page))

if __name__ == "__main__":
    ft.run(main)  # ft.app() устарел (DeprecationWarning) — используется ft.run()