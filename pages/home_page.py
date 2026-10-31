import flet as ft
import pandas as pd
# tkinter используется только для диалога выбора пути сохранения файлов;
# импорт выполняется лениво внутри методов, чтобы приложение запускалось
# даже на системах без установленной среды X11/tkinter.
import os
import shutil
import base64
from openpyxl.utils import get_column_letter
from datetime import datetime, timedelta
from database import add_student, get_students, check_user, search_students_by_multiple_params, add_encouragement, get_encouragements_by_student, add_penalty, get_penalties_by_student, search_students_by_name_part, get_subjects_by_name_part, log_action, get_users, add_user, update_user_role, delete_user, get_logs, get_user_by_id, update_user_password
# Слой репозиториев: UI больше не пишет SQL напрямую (см. repositories.py)
import repositories as repo
from constants import ROLES, ADMIN_ROLE, DEFAULT_ROLE, EDITABLE_STUDENT_FIELDS
from pages.registry import get_page
from utils import session_get, session_set, session_clear


class KantslerApp(ft.Column):
    def __init__(self, page):
        super().__init__()
        if page is None:
            raise ValueError("Page is null")
        # Защита от прямого входа без авторизации (например, вызов из консоли/отладки)
        if not session_get(page, "username"):
            page.controls.clear()
            page.add(get_page("LoginPage")(page))
            page.update()
            return
        self._page = page
        self.username = session_get(self._page, "username")
        
        # Кнопки основного меню
        self.search_button = ft.ElevatedButton("Поиск курсанта", width=300, on_click=self.go_to_search_page)
        self.kadri_button = ft.ElevatedButton("Кадровая работа", width=300, on_click=self.kadri_work_click)
        self.studi_button = ft.ElevatedButton("Учебная работа", width=300, on_click=self.studi_work_click)
        self.vpr_button = ft.ElevatedButton("Военно-политическая работа", width=300, on_click=self.vpr_click)
        self.premia_button = ft.ElevatedButton("Премии", width=300, on_click=self.premia_click)
        self.personal_file_button = ft.ElevatedButton("Личное дело", width=300, on_click=self.personal_file_click)
        self.logout_button = ft.ElevatedButton("Выход", width=150, on_click=self.logout_click)  # Уменьшаем ширину кнопки "Выход"

        if self.kadri_button is None:
            raise ValueError("Kadri button is null")
        if self.studi_button is None:
            raise ValueError("Studi button is null")
        if self.vpr_button is None:
            raise ValueError("Vpr button is null")

        # Основное меню в столбце
        main_menu = ft.Column(
            controls=[
                self.search_button,
                self.kadri_button,
                self.studi_button,
                self.vpr_button,
                self.premia_button,
                self.personal_file_button,
            ],
            alignment=ft.MainAxisAlignment.START,
            #horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )

        # Заголовок и кнопка "Выход" в строке
        header_row = ft.Row(
            controls=[
                ft.Text("Главное меню", size=20, weight="bold"),
                ft.Container(expand=True),  # Растягиваемый контейнер для выравнивания кнопки "Выход" вправо
                self.logout_button,
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,  # Распределяем элементы по краям
        )

        # Инициализация списка controls
        self.controls = [
            header_row,  # Строка с заголовком и кнопкой "Выход"
            main_menu,   # Основное меню
            ft.Divider() # Разделитель
        ]

        # Добавляем кнопки для администратора, если роль соответствует
        self.role = session_get(page, "role")
        if self.role == ADMIN_ROLE:
            self.users_button = ft.ElevatedButton("Пользователи", width=300, on_click=self.users_click)
            self.logs_button = ft.ElevatedButton("Журнал", width=300, on_click=self.logs_click)
            self.controls.extend([self.users_button, self.logs_button])
        
        self.controls.append(ft.Divider())

    # Обработчик нажатия кнопки "Поиск курсантов"
    def go_to_search_page(self, e):
        self._page.controls.clear()
        self._page.add(get_page("SearchPage")(self._page))
        self._page.update()

    # Обработчик нажатия кнопки "Кадровая работа"
    def kadri_work_click(self, e):
        if self._page:
            self._page.controls.clear()
            self._page.add(get_page("KadriWorkPage")(self._page))
            self._page.update()

    # Обработчик нажатия кнопки "Учебная работа"
    def studi_work_click(self, e):
        self._page.controls.clear()
        self._page.add(get_page("SessionResultsPage")(self._page))
        self._page.update()

    # Обработчик нажатия кнопки "Военно-политическая работа"
    def vpr_click(self, e):
        self._page.controls.clear()
        self._page.add(get_page("VprWorkPage")(self._page))
        self._page.update()

    # Обработчик нажатия кнопки "Премии"
    def premia_click(self, e):
        self._page.controls.clear()        
        self._page.add(get_page("PremiaWorkPage")(self._page))
        self._page.update()

    # Обработчик нажатия кнопки "Личное дело"
    def personal_file_click(self, e):
        self._page.controls.clear()
        self._page.add(get_page("PersonalFilePage")(self._page))
        self._page.update()

    def users_click(self, e):
        log_action(self.username, "Переход на страницу управления пользователями")
        self._page.controls.clear()
        self._page.add(get_page("UsersPage")(self._page))
        self._page.update()

    def logs_click(self, e):
        log_action(self.username, "Переход на страницу журнала")
        self._page.controls.clear()
        self._page.add(get_page("LogsPage")(self._page))
        self._page.update()
    
    # Обработчик для кнопки выхода
    def logout_click(self, e):
        log_action(self.username, "Выход из учетной записи")
        session_clear(self._page)  # Очищаем сессию
        self._page.controls.clear()
        self._page.add(get_page("LoginPage")(self._page))  # Возвращаемся на страницу входа
        self._page.update()
