import flet as ft
import pandas as pd
from tkinter import filedialog
from tkinter import Tk
from openpyxl.utils import get_column_letter
from datetime import datetime, timedelta
from database import add_student, get_students, check_user, execute_query, search_students_by_multiple_params, add_encouragement, get_encouragements_by_student, add_penalty, get_penalties_by_student, search_students_by_name_part, get_subjects_by_name_part

class LoginPage(ft.Column):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.username = ft.TextField(label="Имя пользователя", width=300)
        self.password = ft.TextField(label="Пароль", width=300, password=True)
        self.login_button = ft.ElevatedButton("Войти", on_click=self.login_click)
        self.error_text = ft.Text(color="red")

        if self.page is None:
            raise ValueError("Page is null")
        if self.username is None:
            raise ValueError("Username is null")
        if self.password is None:
            raise ValueError("Password is null")
        if self.login_button is None:
            raise ValueError("Login button is null")
        if self.error_text is None:
            raise ValueError("Error text is null")

        self.controls = [
            ft.Text("Вход в систему", size=20, weight="bold"),
            self.username,
            self.password,
            self.login_button,
            self.error_text
        ]

    # Обработчик нажатия кнопки "Войти"
    def login_click(self, e):
        try:
            username = self.username.value.strip() if self.username and self.username.value else None
            password = self.password.value.strip() if self.password and self.password.value else None

            if not username or not password:
                self.error_text.value = "Заполните все поля"
            else:
                user = check_user(username, password)
                if user:
                    self.page.controls.clear()
                    #self.page.add(SearchPage(self.page))
                    self.page.add(KantslerApp(self.page))
                else:
                    self.error_text.value = "Неверное имя пользователя или пароль"

            self.page.update()
        except Exception as ex:
            self.error_text.value = f"Произошла ошибка: {ex}"
            self.page.update()

class KantslerApp(ft.Column):
    def __init__(self, page):
        super().__init__()
        if page is None:
            raise ValueError("Page is null")
        self.page = page
        self.search_button = ft.ElevatedButton("Поиск курсанта", width=300, on_click=self.go_to_search_page)
        self.kadri_button = ft.ElevatedButton("Кадровая работа", width=300, on_click=self.kadri_work_click)
        self.studi_button = ft.ElevatedButton("Учебная работа", width=300, on_click=self.studi_work_click)
        self.vpr_button = ft.ElevatedButton("Военно-политическая работа", width=300, on_click=self.vpr_click)
        self.premia_button = ft.ElevatedButton("Премии", width=300, on_click=self.premia_click)

        if self.kadri_button is None:
            raise ValueError("Kadri button is null")
        if self.studi_button is None:
            raise ValueError("Studi button is null")
        if self.vpr_button is None:
            raise ValueError("Vpr button is null")

        self.controls = [
            ft.Text("Главное меню", size=20, weight="bold"),
            self.search_button,
            self.kadri_button,
            self.studi_button,
            self.vpr_button,
            self.premia_button,
            ft.Divider()
        ]

    # Обработчик нажатия кнопки "Поиск курсантов"
    def go_to_search_page(self, e):
        self.page.controls.clear()
        self.page.add(SearchPage(self.page))
        self.page.update()

    # Обработчик нажатия кнопки "Кадровая работа"
    def kadri_work_click(self, e):
        if self.page:
            self.page.controls.clear()
            self.page.add(KadriWorkPage(self.page))
            self.page.update()

    # Обработчик нажатия кнопки "Учебная работа"
    def studi_work_click(self, e):
        self.page.controls.clear()
        self.page.add(SessionResultsPage(self.page))
        self.page.update()

    # Обработчик нажатия кнопки "Военно-политическая работа"
    def vpr_click(self, e):
        self.page.controls.clear()
        self.page.add(VprWorkPage(self.page))
        self.page.update()

    # Обработчик нажатия кнопки "Премии"
    def premia_click(self, e):
        self.page.controls.clear()        
        self.page.add(PremiaWorkPage(self.page))
        self.page.update()

class SearchPage(ft.Column):
    def __init__(self, page):
        super().__init__()
        self.page = page
        
        # Основное поле для поиска по фамилии
        self.search_surname = ft.TextField(label="Фамилия", width=300)
        
        # Выпадающий список для выбора дополнительных полей
        self.additional_fields_dropdown = ft.Dropdown(
            label="Добавить поле для поиска",
            options=[
                ft.dropdown.Option("Имя"),
                ft.dropdown.Option("Отчество"),
                ft.dropdown.Option("Группа"),
                ft.dropdown.Option("Курс"),
                ft.dropdown.Option("Возраст"),
                ft.dropdown.Option("Пол"),
                ft.dropdown.Option("Дата рождения"),
                ft.dropdown.Option("Место рождения"),
                ft.dropdown.Option("Гражданство"),
                ft.dropdown.Option("Национальность"),
                ft.dropdown.Option("Вероисповедание"),
                ft.dropdown.Option("Семейное положение"),
                ft.dropdown.Option("Место жительства"),
                ft.dropdown.Option("Вредные привычки"),
                ft.dropdown.Option("Состояние здоровья"),
                ft.dropdown.Option("Интересы"),
                ft.dropdown.Option("Навыки"),

            ],
            on_change=self.add_additional_field
        )
        
        # Контейнер для дополнительных полей
        self.additional_fields_container = ft.Column()
        
        # Кнопка для выполнения поиска
        self.search_button = ft.ElevatedButton("Искать", on_click=self.perform_search)
        
        # Кнопка для возврата на главную страницу
        self.back_button = ft.ElevatedButton("Назад", on_click=self.back_to_main)
        
        # Контейнер для отображения результатов поиска
        self.results_container = ft.Column()
        
        # Добавляем все элементы на страницу
        self.controls = [
            ft.Text("Поиск курсантов", size=20, weight="bold"),
            self.search_surname,
            self.additional_fields_container,
            self.additional_fields_dropdown,
            self.search_button,
            self.back_button,
            self.results_container
        ]

        # Словарь для хранения дополнительных полей
        self.additional_fields = {
            "Имя": None,
            "Отчество": None,
            "Группа": None,
            "Курс": None,
            "Возраст": None,
            "Пол": None,
            "Дата рождения": None,
            "Место рождения": None,
            "Гражданство": None,
            "Национальность": None,
            "Вероисповедание": None,
            "Семейное положение": None,
            "Место жительства": None,
            "Вредные привычки": None,
            "Состояние здоровья": None,
            "Интересы": None,
            "Навыки": None,
        }

    # Обработчик добавления дополнительного поля
    def add_additional_field(self, e):
        selected_field = self.additional_fields_dropdown.value
        
        # Если поле уже добавлено, ничего не делаем
        if self.additional_fields[selected_field] is not None:
            return
        
        # Создаем поле для ввода в зависимости от выбранного параметра
        if selected_field == "Имя":
            field = ft.TextField(label="Имя", width=300)
        elif selected_field == "Отчество":
            field = ft.TextField(label="Отчество", width=300)
        elif selected_field == "Группа":
            field = ft.TextField(label="Группа", width=300)
        elif selected_field == "Курс":
            field = ft.TextField(label="Курс", width=300)
        elif selected_field == "Возраст":
            field = ft.TextField(label="Возраст", width=300)
        elif selected_field == "Пол":
            field = ft.TextField(label="Пол", width=300)
        elif selected_field == "Дата рождения":
            field = ft.TextField(label="Дата рождения", width=300)
        elif selected_field == "Место рождения":
            field = ft.TextField(label="Место рождения", width=300)
        elif selected_field == "Гражданство":
            field = ft.TextField(label="Гражданство", width=300)
        elif selected_field == "Национальность":
            field = ft.TextField(label="Национальность", width=300)
        elif selected_field == "Вероисповедание":
            field = ft.TextField(label="Вероисповедание", width=300)
        elif selected_field == "Семейное положение":
            field = ft.TextField(label="Семейное положение", width=300)
        elif selected_field == "Место жительства":
            field = ft.TextField(label="Место жительства", width=300)
        elif selected_field == "Вредные привычки":
            field = ft.TextField(label="Вредные привычки", width=300)
        elif selected_field == "Состояние здоровья":
            field = ft.TextField(label="Состояние здоровья", width=300)
        elif selected_field == "Интересы":
            field = ft.TextField(label="Интересы", width=300)
        elif selected_field == "Навыки":
            field = ft.TextField(label="Навыки", width=300)
        
        # Сохраняем поле в словаре
        self.additional_fields[selected_field] = field
        
        # Добавляем поле на страницу
        self.additional_fields_container.controls.append(field)
        self.page.update()

    # Обработчик выполнения поиска
    def perform_search(self, e):
        surname = self.search_surname.value.strip()
        
        # Собираем данные из дополнительных полей
        name = self.additional_fields["Имя"].value.strip() if self.additional_fields["Имя"] else None
        lastname = self.additional_fields["Отчество"].value.strip() if self.additional_fields["Отчество"] else None
        group = self.additional_fields["Группа"].value.strip() if self.additional_fields["Группа"] else None
        course = self.additional_fields["Курс"].value.strip() if self.additional_fields["Курс"] else None
        age = self.additional_fields["Возраст"].value.strip() if self.additional_fields["Возраст"] else None
        gender = self.additional_fields["Пол"].value.strip() if self.additional_fields["Пол"] else None
        birthday = self.additional_fields["Дата рождения"].value.strip() if self.additional_fields["Дата рождения"] else None
        birthplace = self.additional_fields["Место рождения"].value.strip() if self.additional_fields["Место рождения"] else None
        citizenship = self.additional_fields["Гражданство"].value.strip() if self.additional_fields["Гражданство"] else None
        nationality = self.additional_fields["Национальность"].value.strip() if self.additional_fields["Национальность"] else None
        religion = self.additional_fields["Вероисповедание"].value.strip() if self.additional_fields["Вероисповедание"] else None
        marital_status = self.additional_fields["Семейное положение"].value.strip() if self.additional_fields["Семейное положение"] else None
        residence = self.additional_fields["Место жительства"].value.strip() if self.additional_fields["Место жительства"] else None
        bad_habits = self.additional_fields["Вредные привычки"].value.strip() if self.additional_fields["Вредные привычки"] else None
        health_status = self.additional_fields["Состояние здоровья"].value.strip() if self.additional_fields["Состояние здоровья"] else None
        interests = self.additional_fields["Интересы"].value.strip() if self.additional_fields["Интересы"] else None
        skills = self.additional_fields["Навыки"].value.strip() if self.additional_fields["Навыки"] else None
        
        # Вызов функции поиска по нескольким параметрам
        students = search_students_by_multiple_params(
            surname=surname if surname else None,
            name=name if name else None,
            lastname=lastname if lastname else None,
            group_name=group if group else None,
            course=course if course else None,
            age=age if age else None,
            gender=gender if gender else None,
            birthday=birthday if birthday else None,
            birthplace=birthplace if birthplace else None,
            citizenship=citizenship if citizenship else None,
            nationality=nationality if nationality else None,
            religion=religion if religion else None,
            marital_status=marital_status if marital_status else None,
            residence=residence if residence else None,
            bad_habits=bad_habits if bad_habits else None,
            health_status=health_status if health_status else None,
            interests=interests if interests else None,
            skills=skills if skills else None
        )
        
        # Очистка контейнера с результатами
        self.results_container.controls.clear()
        
        if students:
            self.results_container.controls.append(ft.Text("Результаты поиска:", size=16, weight="bold"))
            for student in students:
                self.results_container.controls.append(
                    ft.Text(f"{student[1]} {student[2]} {student[3]} (Группа: {student[5]}, Курс: {student[4]})")
                )
        else:
            self.results_container.controls.append(ft.Text("Курсанты не найдены.", color="red"))
        
        # Обновляем страницу
        self.page.update()

    # Обработчик возврата на главную страницу
    def back_to_main(self, e):
        self.page.controls.clear()
        self.page.add(KantslerApp(self.page))
        self.page.update()

class KadriWorkPage(ft.Column):
    def __init__(self, page):
        super().__init__()
        if page is None:
            raise ValueError("Page is null")
        self.page = page
        self.add_student_button = ft.ElevatedButton("Добавить курсанта", width=300, on_click=self.add_student_click)
        self.show_students_button = ft.ElevatedButton("Показать курсанта", width=300, on_click=self.show_students_click)
        self.add_encouragement_button = ft.ElevatedButton("Добавить поощрение", width=300, on_click=self.encouragement_click)
        self.add_penalty_button = ft.ElevatedButton("Добавить взыскание", width=300, on_click=self.penalty_click)
        self.change_position_button = ft.ElevatedButton("Изменить должность", width=300, on_click=self.go_to_position_change_page)
        self.back_button = ft.ElevatedButton("Назад", on_click=self.back_click)

        if self.add_student_button is None:
            raise ValueError("Add student button is null")
        if self.show_students_button is None:
            raise ValueError("Show students button is null")
        if self.back_button is None:
            raise ValueError("Back button is null")

        self.controls = [
            ft.Text("Кадровая работа", size=20, weight="bold"),
            self.add_student_button,
            self.show_students_button,
            self.add_encouragement_button,
            self.add_penalty_button,
            self.change_position_button,
            self.back_button
        ]

    # Обработчик нажатия кнопки "Добавить курсанта"
    def add_student_click(self, e):
        self.page.controls.clear()
        self.page.add(AddStudentPage(self.page))
        self.page.update()

    # Обработчик нажатия кнопки "Показать курсанта"
    def show_students_click(self, e):
        self.page.controls.clear()
        self.page.add(ShowStudentsPage(self.page))
        self.page.update()

    # Обработчик нажатия кнопки "Добавить поощрение"
    def encouragement_click(self, e):
        self.page.controls.clear()
        self.page.add(EncouragementWorkPage(self.page))
        self.page.update()

    # Обработчик нажатия кнопки "Добавить взыскание"
    def penalty_click(self, e):
        self.page.controls.clear()
        self.page.add(PenaltyWorkPage(self.page))
        self.page.update()

    # Обработчик нажатия кнопки "Изменить должность"
    def go_to_position_change_page(self, e):
        self.page.controls.clear()
        self.page.add(PositionChangePage(self.page))
        self.page.update()

    # Обработчик нажатия кнопки "Назад"
    def back_click(self, e):
        self.page.controls.clear()
        self.page.add(KantslerApp(self.page))
        self.page.update()

class AddStudentPage(ft.Column):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.scroll = True  # Включаем прокрутку для Column
        self.expand = True  # Занимаем всё доступное пространство

        self.back_button = ft.ElevatedButton("Назад", on_click=self.back_click)
        self.save_button = ft.ElevatedButton("Сохранить", on_click=self.save_click)

        self.o_surname = ft.TextField(label="Фамилия", width=300)
        self.o_name = ft.TextField(label="Имя", width=300)
        self.o_lastname = ft.TextField(label="Отчество", width=300)
        self.o_course = ft.TextField(label="Курс набора", width=300)
        self.o_group_name = ft.TextField(label="Группа", width=300)
        self.o_gender = ft.Dropdown(
            label="Пол",
            options=[
                ft.dropdown.Option("Мужской"),
                ft.dropdown.Option("Женский")
            ]
        )
        self.o_age = ft.TextField(label="Возраст", width=300)
        self.o_date_of_birth = ft.TextField(label="Дата рождения", width=300)
        self.o_place_of_birth = ft.TextField(label="Место рождения", width=910)
        self.o_citizenship = ft.TextField(label="Гражданство", width=300)
        self.o_nationality = ft.TextField(label="Национальность", width=300)
        self.o_religion = ft.TextField(label="Вероисповедание", width=300)
        self.o_marital_status = ft.TextField(label="Семейное положение", width=300)
        self.kontact_residential_address = ft.TextField(label="Место жительства", width=910)
        self.kontact_number = ft.TextField(label="Номер телефона", width=300)
        self.kontact_email = ft.TextField(label="Электронная почта", width=300)
        self.o_photo = ft.TextField(label="Фотография", width=300)
        self.o_occupation_before_military_service = ft.TextField(label="Деятельность до военной службы", width=300)
        self.o_bad_habits = ft.TextField(label="Вредные привычки", width=300)
        self.o_health_status = ft.TextField(label="Состояние здоровья", width=300)
        self.o_sports_categories = ft.TextField(label="Виды спорта", width=300)
        self.o_interests = ft.TextField(label="Интересы", width=300)
        self.o_skills = ft.TextField(label="Навыки", width=300)
        self.o_sociometric_indicators = ft.TextField(label="Социометрические показатели", width=300)
        
        o_info = ft.ExpansionTile(
            title=ft.Text("Общие данные"),
            subtitle=ft.Text("Основная информация о курсанте"),
            affinity=ft.TileAffinity.PLATFORM,
            initially_expanded=True,
            maintain_state=True,
            collapsed_text_color=ft.colors.RED,
            text_color=ft.colors.RED,
            controls=[
                ft.Column(
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.o_surname,
                                    self.o_name,
                                    self.o_lastname,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.o_course,
                                    self.o_group_name,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.o_gender,
                                    self.o_age,
                                    self.o_date_of_birth,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.o_place_of_birth,
                                ],
                            ),
                            margin=ft.margin.only(bottom=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.o_citizenship,
                                    self.o_nationality,
                                    self.o_religion,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.o_marital_status,
                                    self.kontact_number,
                                    self.kontact_email,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.kontact_residential_address,
                                ],
                            ),
                            margin=ft.margin.only(bottom=10),
                        ),
                        ft.ExpansionTile(
                            title=ft.Text("Дополнительные данные"),
                            affinity=ft.TileAffinity.LEADING,
                            initially_expanded=False,
                            collapsed_text_color=ft.colors.BLUE,
                            text_color=ft.colors.BLUE,
                            controls=[
                                ft.Container(
                                    content=ft.Row(
                                        controls=[
                                            self.o_occupation_before_military_service,
                                        ],
                                        spacing=5,
                                    ),
                                    margin=ft.margin.only(bottom=10, top=10),
                                ),
                                ft.Container(
                                    content=ft.Row(
                                        controls=[
                                            self.o_bad_habits,
                                            self.o_health_status,
                                            self.o_sports_categories,
                                        ],
                                        spacing=5,
                                    ),
                                    margin=ft.margin.only(bottom=10, top=10),
                                ),
                                ft.Container(
                                    content=ft.Row(
                                        controls=[
                                            self.o_interests,
                                            self.o_skills,
                                            self.o_sociometric_indicators,
                                        ],
                                        spacing=5,
                                    ),
                                    margin=ft.margin.only(bottom=10, top=10),
                                ),
                            ],
                        ),
                    ],
                ),
            ],
        )

        self.ld_passport_series = ft.TextField(label="Серия", width= 300)
        self.ld_pasport_number = ft.TextField(label="Номер", width= 300)
        self.ld_pasport_date_given = ft.TextField(label="Дата выдачи", width= 300)
        self.ld_pasport_unit_code_given = ft.TextField(label="Код подразделения", width= 300)
        self.ld_pasport_place_given = ft.TextField(label="Кем выдан", width= 605)
        self.ld_passport_children = ft.TextField(label="Количество детей", width= 300)
        self.ld_vb_personal_number = ft.TextField(label="Личный номер", width= 300)
        self.ld_vb_series = ft.TextField(label="Серия", width= 300)
        self.ld_vb_number = ft.TextField(label="Номер", width= 300)
        self.ld_vb_date_given = ft.TextField(label="Дата выдачи", width= 300)
        self.ld_vb_place_given = ft.TextField(label="Кем выдан", width= 300)
        self.ld_vb_vs_date_of_conscription = ft.TextField(label="Дата призыва", width= 300)
        self.ld_vb_vs_called_upon = ft.TextField(label="Кем призван", width= 605)
        self.ld_vb_post_post = ft.TextField(label="Должность по штату", width= 300)
        self.ld_vb_post_assigned = ft.TextField(label="Кем назначен", width= 300)
        self.ld_vb_post_date_assigned = ft.TextField(label="Дата назначения", width= 300)
        self.ld_vb_post_number_order = ft.TextField(label="Номер приказа", width= 300)
        self.ld_vb_rank_rank = ft.TextField(label="Звание", width= 300)
        self.ld_vb_rank_assigned = ft.TextField(label="Кем присвоено", width= 300)
        self.ld_vb_rank_date_assigned = ft.TextField(label="Дата присвоения", width= 300)
        self.ld_vb_rank_number_order = ft.TextField(label="Номер приказа", width= 300)
        self.ld_vb_fingerprinting_date = ft.TextField(label="Дата проведения дактилоскопии", width= 300)
        self.ld_vb_fingerprinting_place = ft.TextField(label="Место проведения дактилоскопии", width= 605)
        self.ld_vb_contract_number = ft.TextField(label="Какой по счету", width= 300)
        self.ld_vb_contract_term = ft.TextField(label="Срок контракта", width= 300)
        self.ld_vb_contract_date = ft.TextField(label="Дата заклячения", width= 300)
        self.ld_vb_contract_number_order = ft.TextField(label="Номер приказа", width= 300)
        self.ld_inn = ft.TextField(label="Номер ИНН", width= 300)
        self.ld_snils = ft.TextField(label="Номер СНИЛС", width= 300)
        self.ld_oms = ft.TextField(label="Номер ОМС", width= 300)
        self.ld_education_tip = ft.TextField(label="Тип", width= 300)
        self.ld_education_level = ft.TextField(label="Уровень образования", width= 300)
        self.ld_education_series = ft.TextField(label="Серия", width= 300)
        self.ld_education_number = ft.TextField(label="Номер", width= 300)
        self.ld_education_date_given = ft.TextField(label="Дата выдачи", width= 300)
        self.ld_education_name_given = ft.TextField(label="Образовательная организация", width= 910)
        self.ld_education_city = ft.TextField(label="Город", width= 300)
        self.ld_education_qualification = ft.TextField(label="Квалификация", width= 300)
        self.ld_education_specialization = ft.TextField(label="Специальность", width= 300)
        self.ld_education_form = ft.TextField(label="Форма обучения", width= 300)
        self.ld_drl_series = ft.TextField(label="Серия", width= 300)
        self.ld_drl_number = ft.TextField(label="Номер", width= 300)
        self.ld_drl_date_given = ft.TextField(label="Дата выдачи", width= 300)
        self.ld_drl_date_end = ft.TextField(label="Дата окончания действия", width= 300)
        self.ld_drl_unit_code_given = ft.TextField(label="Код подразделения ГИБДД", width= 300)
        self.ld_drl_category = ft.TextField(label="Категория ТС", width= 300)
        self.ld_ccv_series = ft.TextField(label="Серия", width= 300)
        self.ld_ccv_number = ft.TextField(label="Номер", width= 300)
        self.ld_ccv_date_given = ft.TextField(label="Дата выдачи", width= 300)
        self.ld_pvk_date_counted = ft.TextField(label="Дата съезда", width= 300)
        self.ld_pvk_address = ft.TextField(label="Адрес проживания", width= 300)
        self.ld_pvk_type_property = ft.TextField(label="Тип собственности", width= 300)
        self.ld_pvk_additional_number = ft.TextField(label="Дополнительный номер телефона", width= 300)
        self.ld_pvk_messenger_main = ft.TextField(label="Основной посыльный", width= 300)
        self.ld_pvk_messenger_additional = ft.TextField(label="Запасной посыльный", width= 300)


        ld_info = ft.ExpansionTile(
            title=ft.Text("Личные документы"),
            subtitle=ft.Text("Личные документы курсанта"),
            affinity=ft.TileAffinity.PLATFORM,
            initially_expanded=False,
            maintain_state=True,
            collapsed_text_color=ft.colors.RED,
            text_color=ft.colors.RED,
            controls=[
                ft.ExpansionTile(
                    title=ft.Text("Паспорт"),
                    affinity=ft.TileAffinity.LEADING,
                    initially_expanded=False,
                    collapsed_text_color=ft.colors.BLUE,
                    text_color=ft.colors.BLUE,
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_passport_series,
                                    self.ld_pasport_number,
                                    self.ld_pasport_date_given,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_pasport_unit_code_given,
                                    self.ld_pasport_place_given,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_passport_children
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                    ],
                ),
                ft.ExpansionTile(
                    title=ft.Text("Военный билет"),
                    affinity=ft.TileAffinity.LEADING,
                    initially_expanded=False,
                    collapsed_text_color=ft.colors.BLUE,
                    text_color=ft.colors.BLUE,
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_vb_personal_number,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_vb_series,
                                    self.ld_vb_number,
                                    self.ld_vb_date_given,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_vb_place_given,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_vb_vs_date_of_conscription,
                                    self.ld_vb_vs_called_upon,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_vb_post_post,
                                    self.ld_vb_post_assigned,
                                    self.ld_vb_post_date_assigned,
                                    self.ld_vb_post_number_order,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_vb_rank_rank,
                                    self.ld_vb_rank_assigned,
                                    self.ld_vb_rank_date_assigned,
                                    self.ld_vb_rank_number_order, 
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_vb_fingerprinting_date,
                                    self.ld_vb_fingerprinting_place,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_vb_contract_number,
                                    self.ld_vb_contract_term,
                                    self.ld_vb_contract_date,
                                    self.ld_vb_contract_number_order
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),  
                    ],
                ),
                ft.ExpansionTile(
                    title=ft.Text("ИНН"),
                    affinity=ft.TileAffinity.LEADING,
                    initially_expanded=False,
                    collapsed_text_color=ft.colors.BLUE,
                    text_color=ft.colors.BLUE,
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_inn
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                    ],
                ),
                ft.ExpansionTile(
                    title=ft.Text("СНИЛС"),
                    affinity=ft.TileAffinity.LEADING,
                    initially_expanded=False,
                    collapsed_text_color=ft.colors.BLUE,
                    text_color=ft.colors.BLUE,
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_snils
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                    ],
                ),
                ft.ExpansionTile(
                    title=ft.Text("ОМС"),
                    affinity=ft.TileAffinity.LEADING,
                    initially_expanded=False,
                    collapsed_text_color=ft.colors.BLUE,
                    text_color=ft.colors.BLUE,
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_oms
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                    ],
                ),
                ft.ExpansionTile(
                    title=ft.Text("Документ об уровне образования"),
                    affinity=ft.TileAffinity.LEADING,
                    initially_expanded=False,
                    collapsed_text_color=ft.colors.BLUE,
                    text_color=ft.colors.BLUE,
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_education_tip,
                                    self.ld_education_level,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_education_series,
                                    self.ld_education_number,
                                    self.ld_education_date_given,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_education_name_given,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_education_city,
                                    self.ld_education_form,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_education_qualification,
                                    self.ld_education_specialization,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                    ],
                ),
                ft.ExpansionTile(
                    title=ft.Text("Водительское удостоверение"),
                    affinity=ft.TileAffinity.LEADING,
                    initially_expanded=False,
                    collapsed_text_color=ft.colors.BLUE,
                    text_color=ft.colors.BLUE,
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_drl_series,
                                    self.ld_drl_number,
                                    self.ld_drl_date_given,   
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_drl_date_end,
                                    self.ld_drl_unit_code_given,
                                    self.ld_drl_category   
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                    ],
                ),
                ft.ExpansionTile(
                    title=ft.Text("Удостоверение ветерана боевых действий"),
                    affinity=ft.TileAffinity.LEADING,
                    initially_expanded=False,
                    collapsed_text_color=ft.colors.BLUE,
                    text_color=ft.colors.BLUE,
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.ld_ccv_series,
                                    self.ld_ccv_number,
                                    self.ld_ccv_date_given  
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),   
                    ],
                ),
            ],
        )

        pvk_info = ft.ExpansionTile(
            title=ft.Text("Документы ПВК"),
            affinity=ft.TileAffinity.PLATFORM,
            initially_expanded=False,
            maintain_state=True,
            collapsed_text_color=ft.colors.RED,
            text_color=ft.colors.RED,
            controls=[
                ft.Container(
                    content=ft.Row(
                        controls=[
                            self.ld_pvk_date_counted,
                            self.ld_pvk_address,
                            self.ld_pvk_additional_number,  
                        ],
                        spacing=5,
                    ),
                    margin=ft.margin.only(bottom=10, top=10),
                ),
                ft.Container(
                    content=ft.Row(
                        controls=[
                            self.ld_pvk_type_property,
                            self.ld_pvk_messenger_main,
                            self.ld_pvk_messenger_additional, 
                        ],
                        spacing=5,
                    ),
                    margin=ft.margin.only(bottom=10, top=10),
                ),
            ],
        )


        self.if_social_origin = ft.TextField(label="Социальное происхождение", width=300)
        self.if_family_composition = ft.TextField(label="Состав семьи", width=300)
        self.if_number_of_children = ft.TextField(label="Количество детей", width=300)
        self.if_dysfunctional_relatives = ft.TextField(label="Неблагополучные родственники", width=300)
        self.rd_father_surname = ft.TextField(label="Фамилия", width=300)
        self.rd_father_name = ft.TextField(label="Имя", width=300)
        self.rd_father_lastname = ft.TextField(label="Отчество", width=300)
        self.rd_father_date_of_birth = ft.TextField(label="Дата рождения", width=300)
        self.rd_father_place_of_birth = ft.TextField(label="Место рождения", width=300)
        self.rd_father_citizenship = ft.TextField(label="Гражданство", width=300)
        self.rd_father_passport_series = ft.TextField(label="Серия паспорта", width=300)
        self.rd_father_passport_number = ft.TextField(label="Номер паспорта", width=300)
        self.rd_father_passport_date_given = ft.TextField(label="Дата выдачи", width=300)
        self.rd_father_passport_place_given = ft.TextField(label="Кем выдан", width=300) 
        self.rd_father_passport_unit_code_given = ft.TextField(label="Код подразделения", width=300)
        self.rd_father_number = ft.TextField(label="Телефон", width=300)
        self.rd_mother_surname = ft.TextField(label="Фамилия", width=300)
        self.rd_mother_name = ft.TextField(label="Имя", width=300)
        self.rd_mother_lastname = ft.TextField(label="Отчество", width=300)
        self.rd_mother_date_of_birth = ft.TextField(label="Дата рождения", width=300)
        self.rd_mother_place_of_birth = ft.TextField(label="Место рождения", width=300)
        self.rd_mother_citizenship = ft.TextField(label="Гражданство", width=300)
        self.rd_mother_passport_series = ft.TextField(label="Серия паспорта", width=300)
        self.rd_mother_passport_number = ft.TextField(label="Номер паспорта", width=300)
        self.rd_mother_passport_date_given = ft.TextField(label="Дата выдачи", width=300)
        self.rd_mother_passport_place_given = ft.TextField(label="Кем выдан", width=300) 
        self.rd_mother_passport_unit_code_given = ft.TextField(label="Код подразделения", width=300)
        self.rd_mother_number = ft.TextField(label="Телефон", width=300)
        self.rd_other_info = ft.TextField(label="Другая информация", width=300)

        family_info = ft.ExpansionTile(
            title=ft.Text("Информация о семье"),
            subtitle=ft.Text("Данные о родственниках курсанта"),
            affinity=ft.TileAffinity.PLATFORM,
            initially_expanded=False,
            maintain_state=True,
            collapsed_text_color=ft.colors.RED,
            text_color=ft.colors.RED,
            controls=[
                ft.ExpansionTile(
                    title=ft.Text("Общие данные"),
                    affinity=ft.TileAffinity.LEADING,
                    initially_expanded=False,
                    collapsed_text_color=ft.colors.BLUE,
                    text_color=ft.colors.BLUE,
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.if_social_origin,
                                    self.if_family_composition,
                                    self.if_number_of_children,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.if_dysfunctional_relatives
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                    ],
                ),
                ft.ExpansionTile(
                    title=ft.Text("Данные отца"),
                    affinity=ft.TileAffinity.LEADING,
                    initially_expanded=False,
                    collapsed_text_color=ft.colors.BLUE,
                    text_color=ft.colors.BLUE,
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.rd_father_surname,
                                    self.rd_father_name,
                                    self.rd_father_lastname,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.rd_father_date_of_birth,
                                    self.rd_father_place_of_birth,
                                    self.rd_father_citizenship,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.rd_father_passport_series,
                                    self.rd_father_passport_number,
                                    self.rd_father_passport_date_given,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.rd_father_passport_place_given,
                                    self.rd_father_passport_unit_code_given,
                                    self.rd_father_number,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ), 
                    ],
                ),
                ft.ExpansionTile(
                    title=ft.Text("Данные матери"),
                    affinity=ft.TileAffinity.LEADING,
                    initially_expanded=False,
                    collapsed_text_color=ft.colors.BLUE,
                    text_color=ft.colors.BLUE,
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.rd_mother_surname,
                                    self.rd_mother_name,
                                    self.rd_mother_lastname,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.rd_mother_date_of_birth,
                                    self.rd_mother_place_of_birth,
                                    self.rd_mother_citizenship,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.rd_mother_passport_series,
                                    self.rd_mother_passport_number,
                                    self.rd_mother_passport_date_given,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),  
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.rd_mother_passport_place_given,
                                    self.rd_mother_passport_unit_code_given,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.rd_mother_number
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),      
                    ],
                ),
                ft.ExpansionTile(
                    title=ft.Text("Другая информация"),
                    affinity=ft.TileAffinity.LEADING,
                    initially_expanded=False,
                    collapsed_text_color=ft.colors.BLUE,
                    text_color=ft.colors.BLUE,
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.rd_other_info
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                    ],
                ),
            ],
        )

        self.da_score_chemistry = ft.TextField(label="Химия", width=200)
        self.da_score_biology = ft.TextField(label="Биология", width=200)
        self.da_score_rusian = ft.TextField(label="Русский язык", width=200)
        self.da_score_fp = ft.TextField(label="Физическая подготовка", width=200)
        self.da_group_number = ft.TextField(label="Группа ПФО", width=200)
        self.da_score_diploma = ft.TextField(label="Средний балл диплома", width=200)
        self.da_additional_education = ft.TextField(label="Дополнительное образование", width=300)

        da_info = ft.ExpansionTile(
            title=ft.Text("Данные при поступлении"),
            affinity=ft.TileAffinity.PLATFORM,
            initially_expanded=False,
            maintain_state=True,
            collapsed_text_color=ft.colors.RED,
            text_color=ft.colors.RED,
            controls=[
                ft.ExpansionTile(
                    title=ft.Text("Баллы при поступлении"),
                    affinity=ft.TileAffinity.LEADING,
                    initially_expanded=False,
                    collapsed_text_color=ft.colors.BLUE,
                    text_color=ft.colors.BLUE,
                    controls=[
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.da_score_chemistry,
                                    self.da_score_biology,
                                    self.da_score_rusian,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.da_score_fp,
                                    self.da_group_number,
                                    self.da_score_diploma,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.da_additional_education,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10, top=10),
                        ),
                    ],
                ),
            ],
        )

        button_base = ft.Container(
            content=ft.Row(
                controls=[
                    self.back_button,
                    self.save_button
                ]
            )
        )
        # Добавляем все элементы в Column
        self.controls = [
            ft.Text("Добавление курсанта", size=20, weight="bold"),
            o_info,
            ld_info,
            pvk_info,
            family_info,
            da_info,
            button_base
        ]

    def save_click(self, e):
        self.da_summary_score = f"{int(self.da_score_chemistry.value) + int(self.da_score_biology.value) + int(self.da_score_rusian.value) + int(self.da_score_fp.value)}"
        def format_date(date_str):
            if not date_str:  # Если дата не указана, возвращаем None
                return None
            try:
                return datetime.strptime(date_str, "%d.%m.%Y").strftime("%Y-%m-%d")
            except ValueError:
                raise ValueError(f"Некорректный формат даты: {date_str}. Используйте ДД.ММ.ГГГГ")
        
        try:
            # Собираем данные из всех полей
            student_data = {
                "o_surname": self.o_surname.value,
                "o_name": self.o_name.value,
                "o_lastname": self.o_lastname.value,
                "o_course": self.o_course.value,
                "o_group_name": self.o_group_name.value,
                "o_gender": self.o_gender.value,
                "o_age": self.o_age.value,
                "o_date_of_birth": format_date(self.o_date_of_birth.value),
                "o_place_of_birth": self.o_place_of_birth.value,
                "o_citizenship": self.o_citizenship.value,
                "o_nationality": self.o_nationality.value,
                "o_religion": self.o_religion.value,
                "o_marital_status": self.o_marital_status.value,
                "o_occupation_before_military_service": self.o_occupation_before_military_service.value,
                "o_bad_habits": self.o_bad_habits.value,
                "o_health_status": self.o_health_status.value,
                "o_sports_categories": self.o_sports_categories.value,
                "o_interests": self.o_interests.value,
                "o_skills": self.o_skills.value,
                "o_sociometric_indicators": self.o_sociometric_indicators.value,
                "kontact_residential_address": self.kontact_residential_address.value,
                "kontact_number": self.kontact_number.value,
                "kontact_email": self.kontact_email.value,
                "o_photo": self.o_photo.value,
                "ld_passport_series": self.ld_passport_series.value,
                "ld_passport_number": self.ld_pasport_number.value,
                "ld_passport_date_given": format_date(self.ld_pasport_date_given.value),
                "ld_passport_unit_code_given": self.ld_pasport_unit_code_given.value,
                "ld_passport_place_given": self.ld_pasport_place_given.value,
                "ld_passport_children": self.ld_passport_children.value,
                "ld_vb_personal_number": self.ld_vb_personal_number.value,
                "ld_vb_series": self.ld_vb_series.value,
                "ld_vb_number": self.ld_vb_number.value,
                "ld_vb_date_given": format_date(self.ld_vb_date_given.value),
                "ld_vb_place_given": self.ld_vb_place_given.value,
                "ld_vb_vs_date_of_conscription": format_date(self.ld_vb_vs_date_of_conscription.value),
                "ld_vb_vs_called_upon": self.ld_vb_vs_called_upon.value,
                "ld_vb_post_post": self.ld_vb_post_post.value,
                "ld_vb_post_assigned": self.ld_vb_post_assigned.value,
                "ld_vb_post_date_assigned": format_date(self.ld_vb_post_date_assigned.value),
                "ld_vb_post_number_order": self.ld_vb_post_number_order.value,
                "ld_vb_rank_rank": self.ld_vb_rank_rank.value,
                "ld_vb_rank_assigned": self.ld_vb_rank_assigned.value,
                "ld_vb_rank_date_assigned": format_date(self.ld_vb_rank_date_assigned.value),
                "ld_vb_rank_number_order": self.ld_vb_rank_number_order.value,
                "ld_vb_fingerprinting_date": format_date(self.ld_vb_fingerprinting_date.value),
                "ld_vb_fingerprinting_place": self.ld_vb_fingerprinting_place.value,
                "ld_vb_contract_number": self.ld_vb_contract_number.value,
                "ld_vb_contract_term": self.ld_vb_contract_term.value,
                "ld_vb_contract_date": format_date(self.ld_vb_contract_date.value),
                "ld_vb_contract_number_order": self.ld_vb_contract_number_order.value,
                "ld_inn": self.ld_inn.value,
                "ld_snils": self.ld_snils.value,
                "ld_oms": self.ld_oms.value,
                "ld_education_tip": self.ld_education_tip.value,
                "ld_education_level": self.ld_education_level.value,
                "ld_education_series": self.ld_education_series.value,
                "ld_education_number": self.ld_education_number.value,
                "ld_education_date_given": format_date(self.ld_education_date_given.value),
                "ld_education_name_given": self.ld_education_name_given.value,
                "ld_education_city": self.ld_education_city.value,
                "ld_education_qualification": self.ld_education_qualification.value,
                "ld_education_specialization": self.ld_education_specialization.value,
                "ld_education_form": self.ld_education_form.value,
                "ld_drl_series": self.ld_drl_series.value,
                "ld_drl_number": self.ld_drl_number.value,
                "ld_drl_date_given": format_date(self.ld_drl_date_given.value),
                "ld_drl_date_end": format_date(self.ld_drl_date_end.value),
                "ld_drl_unit_code_given": self.ld_drl_unit_code_given.value,
                "ld_drl_category": self.ld_drl_category.value,
                "ld_ccv_series": self.ld_ccv_series.value,
                "ld_ccv_number": self.ld_ccv_number.value,
                "ld_ccv_date_given": format_date(self.ld_ccv_date_given.value),
                "ld_pvk_date_counted": format_date(self.ld_pvk_date_counted.value),
                "ld_pvk_address": self.ld_pvk_address.value,
                "ld_pvk_type_property": self.ld_pvk_type_property.value,
                "ld_pvk_additional_number": self.ld_pvk_additional_number.value,
                "ld_pvk_messenger_main": self.ld_pvk_messenger_main.value,
                "ld_pvk_messenger_additional": self.ld_pvk_messenger_additional.value,
                "if_social_origin": self.if_social_origin.value,
                "if_family_composition": self.if_family_composition.value,
                "if_number_of_children": self.if_number_of_children.value,
                "if_dysfunctional_relatives": self.if_dysfunctional_relatives.value,
                "da_score_chemistry": self.da_score_chemistry.value,
                "da_score_biology": self.da_score_biology.value,
                "da_score_rusian": self.da_score_rusian.value,
                "da_score_fp": self.da_score_fp.value,
                "da_summary_score": f"{int(self.da_score_chemistry.value) + int(self.da_score_biology.value) + int(self.da_score_rusian.value) + int(self.da_score_fp.value)}",
                "da_group_number": self.da_group_number.value,
                "da_score_diploma": self.da_score_diploma.value,
                "da_additional_education": self.da_additional_education.value,
                "rd_father_surname": self.rd_father_surname.value,
                "rd_father_name": self.rd_father_name.value,
                "rd_father_lastname": self.rd_father_lastname.value,
                "rd_father_date_of_birth": format_date(self.rd_father_date_of_birth.value),
                "rd_father_place_of_birth": self.rd_father_place_of_birth.value,
                "rd_father_citizenship": self.rd_father_citizenship.value,
                "rd_father_passport_series": self.rd_father_passport_series.value,
                "rd_father_passport_number": self.rd_father_passport_number.value,
                "rd_father_passport_date_given": format_date(self.rd_father_passport_date_given.value),
                "rd_father_passport_place_given": self.rd_father_passport_place_given.value,
                "rd_father_passport_unit_code_given": self.rd_father_passport_unit_code_given.value,
                "rd_father_number": self.rd_father_number.value,
                "rd_mother_surname": self.rd_mother_surname.value,
                "rd_mother_name": self.rd_mother_name.value,
                "rd_mother_lastname": self.rd_mother_lastname.value,
                "rd_mother_date_of_birth": format_date(self.rd_mother_date_of_birth.value),
                "rd_mother_place_of_birth": self.rd_mother_place_of_birth.value,
                "rd_mother_citizenship": self.rd_mother_citizenship.value,
                "rd_mother_passport_series": self.rd_mother_passport_series.value,
                "rd_mother_passport_number": self.rd_mother_passport_number.value,
                "rd_mother_passport_date_given": format_date(self.rd_mother_passport_date_given.value),
                "rd_mother_passport_place_given": self.rd_mother_passport_place_given.value,
                "rd_mother_passport_unit_code_given": self.rd_mother_passport_unit_code_given.value,
                "rd_mother_number": self.rd_mother_number.value,
                "rd_other_info": self.rd_other_info.value,
            }

            add_student(student_data)

            # Очищаем поля ввода
            self.o_surname.value = ""
            self.o_name.value = ""
            self.o_lastname.value = ""
            self.o_course.value = ""
            self.o_group_name.value = ""
            self.o_gender.value = ""
            self.o_age.value = ""
            self.o_date_of_birth.value = ""
            self.o_place_of_birth.value = ""
            self.o_citizenship.value = ""
            self.o_nationality.value = ""
            self.o_religion.value = ""
            self.o_marital_status.value = ""
            self.o_occupation_before_military_service.value = ""
            self.o_bad_habits.value = ""
            self.o_health_status.value = ""
            self.o_sports_categories.value = ""
            self.o_interests.value = ""
            self.o_skills.value = ""
            self.o_sociometric_indicators.value = ""
            self.kontact_residential_address.value = ""
            self.kontact_number.value = ""
            self.kontact_email.value = ""
            self.o_photo.value = ""
            self.ld_passport_series.value = ""
            self.ld_pasport_number.value = ""
            self.ld_pasport_date_given.value = ""
            self.ld_pasport_unit_code_given.value = ""
            self.ld_pasport_place_given.value = ""
            self.ld_passport_children.value = ""
            self.ld_vb_personal_number.value = ""
            self.ld_vb_series.value = ""
            self.ld_vb_number.value = ""
            self.ld_vb_date_given.value = ""
            self.ld_vb_place_given.value = ""
            self.ld_vb_vs_date_of_conscription.value = ""
            self.ld_vb_vs_called_upon.value = ""
            self.ld_vb_post_post.value = ""
            self.ld_vb_post_assigned.value = ""
            self.ld_vb_post_date_assigned.value = ""
            self.ld_vb_post_number_order.value = ""
            self.ld_vb_rank_rank.value = ""
            self.ld_vb_rank_assigned.value = ""
            self.ld_vb_rank_date_assigned.value = ""
            self.ld_vb_rank_number_order.value = ""
            self.ld_vb_fingerprinting_date.value = ""
            self.ld_vb_fingerprinting_place.value = ""
            self.ld_vb_contract_number.value = ""
            self.ld_vb_contract_term.value = ""
            self.ld_vb_contract_date.value = ""
            self.ld_vb_contract_number_order.value = ""
            self.ld_inn.value = ""
            self.ld_snils.value = ""
            self.ld_oms.value = ""
            self.ld_education_tip.value = ""
            self.ld_education_level.value = ""
            self.ld_education_series.value = ""
            self.ld_education_number.value = ""
            self.ld_education_date_given.value = ""
            self.ld_education_name_given.value = ""
            self.ld_education_city.value = ""
            self.ld_education_qualification.value = ""
            self.ld_education_specialization.value = ""
            self.ld_education_form.value = ""
            self.ld_drl_series.value = ""
            self.ld_drl_number.value = ""
            self.ld_drl_date_given.value = ""
            self.ld_drl_date_end.value = ""
            self.ld_drl_unit_code_given.value = ""
            self.ld_drl_category.value = ""
            self.ld_ccv_series.value = ""
            self.ld_ccv_number.value = ""
            self.ld_ccv_date_given.value = ""
            self.ld_pvk_date_counted.value = ""
            self.ld_pvk_address.value = ""
            self.ld_pvk_type_property.value = ""
            self.ld_pvk_additional_number.value = ""
            self.ld_pvk_messenger_main.value = ""
            self.ld_pvk_messenger_additional.value = ""
            self.if_social_origin.value = ""
            self.if_family_composition.value = ""
            self.if_number_of_children.value = ""
            self.if_dysfunctional_relatives.value = ""
            self.da_score_chemistry.value = ""
            self.da_score_biology.value = ""
            self.da_score_rusian.value = ""
            self.da_score_fp.value = ""
            self.da_group_number.value = ""
            self.da_score_diploma.value = ""
            self.da_additional_education.value = ""
            self.rd_father_surname.value = ""
            self.rd_father_name.value = ""
            self.rd_father_lastname.value = ""
            self.rd_father_date_of_birth.value = ""
            self.rd_father_place_of_birth.value = ""
            self.rd_father_citizenship.value = ""
            self.rd_father_passport_series.value = ""
            self.rd_father_passport_number.value = ""
            self.rd_father_passport_date_given.value = ""
            self.rd_father_passport_place_given.value = ""
            self.rd_father_passport_unit_code_given.value = ""
            self.rd_father_number.value = ""
            self.rd_mother_surname.value = ""
            self.rd_mother_name.value = ""
            self.rd_mother_lastname.value = ""
            self.rd_mother_date_of_birth.value = ""
            self.rd_mother_place_of_birth.value = ""
            self.rd_mother_citizenship.value = ""
            self.rd_mother_passport_series.value = ""
            self.rd_mother_passport_number.value = ""
            self.rd_mother_passport_date_given.value = ""
            self.rd_mother_passport_place_given.value = ""
            self.rd_mother_passport_unit_code_given.value = ""
            self.rd_mother_number.value = ""
            self.rd_other_info.value = ""

            # Показываем сообщение успешного созранения
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Курсант успешно добавлен"))
            self.page.snack_bar.open = True
            self.page.update()

        except Exception as ex:
            self.page.snack_bar = ft.SnackBar(content=ft.Text(f"Ошибка: {ex}"))
            self.page.snack_bar.open = True
            self.page.update()

    # Обработчик нажатия кнопки "Назад"
    def back_click(self, e):
        self.page.controls.clear()
        self.page.add(KantslerApp(self.page))
        self.page.update()

class ShowStudentsPage(ft.Column):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.back_button = ft.ElevatedButton("Назад", on_click=self.back_click)

        self.controls = [
            ft.Text("Список курсантов", size=20, weight="bold"),
            ft.DataGrid(
                columns=[
                    ft.DataColumn(label="ID"),
                    ft.DataColumn(label="Имя"),
                    ft.DataColumn(label="Фамилия"),
                    ft.DataColumn(label="Отчество"),
                    ft.DataColumn(label="Курс набора"),
                    ft.DataColumn(label="Группа")
                ],
                rows=[
                    ft.DataRow(cells=[ft.DataCell(str(student.id)), ft.DataCell(student.name), ft.DataCell(student.surname), ft.DataCell(student.lastname), ft.DataCell(str(student.course)), ft.DataCell(student.group_name)]) for student in get_students()
                ]
            ),
            self.back_button
        ]

    # Обработчик нажатия кнопки "Назад"
    def back_click(self, e):
        self.page.controls.clear()        
        self.page.add(KadriWorkPage(self.page))
        self.page.update()

class EncouragementWorkPage(ft.Column):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.scroll = True
        self.expand = True

        # Поле для ввода ФИО курсанта с автодополнением
        self.student_search_field = ft.TextField(
            label="Введите ФИО курсанта",
            width=500,
            on_change=self.update_student_dropdown
        )
        # Выпадающий список для отображения найденных курсантов
        self.student_dropdown = ft.Dropdown(
            width=500,
            options=[],
            visible=False,
            on_change=self.select_student
        )
        self.encouragement_type_field = ft.Dropdown(
            label="Тип поощерения",
            options=[
                ft.dropdown.Option("Благодароность"),
                ft.dropdown.Option("Одобрительное похлопавание по плечу"),
                ft.dropdown.Option("")
            ],
            width=500
        )
        self.reason_field = ft.TextField(label="За что", width=500)
        self.issued_by_field = ft.Dropdown(
            label="От кого",
            options= [
                ft.dropdown.Option("Начальника академии"),
                ft.dropdown.Option("Заместителя начальника академии"),
                ft.dropdown.Option("Начальника факультета"),
                ft.dropdown.Option("Заместителя начальника факультета"),
                ft.dropdown.Option("Начальника курса")
            ],
            width=500
        )
        self.date_field = ft.TextField(label="Дата (ДД.ММ.ГГГГ)", width=245)
        self.order_number_field = ft.TextField(label="Номер приказа", width=250)

        self.date_order_number_field = ft.Row([self.date_field, self.order_number_field], spacing=5)

        # Кнопка для добавления поощерения
        self.add_penalty_button = ft.ElevatedButton("Добавить поощерение", on_click=self.add_penalty_click)

        # Таблица для отображения поощерений
        self.penalties_table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Вид поощерения")),
                ft.DataColumn(ft.Text("За что")),
                ft.DataColumn(ft.Text("От кого")),
                ft.DataColumn(ft.Text("Дата")),
                ft.DataColumn(ft.Text("Номер приказа")),
            ],
            rows=[]
        )

        # Кнопка для возврата на главную страницу
        self.back_button = ft.ElevatedButton("Назад", on_click=self.back_click)

        self.controls = [
            ft.Text("Добавление поощерения", size=20, weight="bold"),
            self.student_search_field,
            self.student_dropdown,
            self.encouragement_type_field,
            self.reason_field,
            self.issued_by_field,
            self.date_order_number_field,
            self.add_penalty_button,
            ft.Divider(),
            self.penalties_table,
            self.back_button
        ]

        # Переменная для хранения выбранного курсанта
        self.selected_student_id = None

    def update_student_dropdown(self, e):
        search_text = self.student_search_field.value.strip()
        if search_text:
            # Ищем курсантов по части ФИО
            students = search_students_by_name_part(search_text)
            if students:
                # Обновляем опции выпадающего списка
                self.student_dropdown.options = [
                    ft.dropdown.Option(
                        text=f"{student[1]} {student[2]} {student[3]}",
                        key=str(student[0])  # Используем ID курсанта как ключ
                    )
                    for student in students
                ]
                self.student_dropdown.visible = True  # Показываем выпадающий список
            else:
                self.student_dropdown.options = []
                self.student_dropdown.visible = False  # Скрываем выпадающий список, если нет результатов
        else:
            # Если поле поиска пустое, очищаем список и скрываем его
            self.student_dropdown.options = []
            self.student_dropdown.visible = False

        self.page.update()

    def select_student(self, e):
        # Получаем выбранного курсанта из выпадающего списка
        selected_student_key = self.student_dropdown.value
        if selected_student_key:
            self.selected_student_id = int(selected_student_key)
            # Обновляем поле ввода текстом выбранного курсанта
            selected_student_text = next(
                option.text for option in self.student_dropdown.options
                if option.key == selected_student_key
            )
            self.student_search_field.value = selected_student_text
            self.student_dropdown.visible = False  # Скрываем выпадающий список после выбора

            # Обновляем таблицу с поощерениями для выбранного курсанта
            self.update_penalties_table(self.selected_student_id)

            # Показываем сообщение о выборе курсанта
            self.page.snack_bar = ft.SnackBar(content=ft.Text(f"Выбран курсант: {selected_student_text}"))
            self.page.snack_bar.open = True
            self.page.update()

    def add_penalty_click(self, e):
        if not self.selected_student_id:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Выберите курсанта"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        encouragement_type = self.encouragement_type_field.value
        reason = self.reason_field.value
        issued_by = self.issued_by_field.value
        date_str = self.date_field.value
        order_number = self.order_number_field.value


        if not date_str or not encouragement_type or not issued_by or not reason:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Заполните все поля"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        # Преобразуем дату из ДД.ММ.ГГГГ в ГГГГ-ММ-ДД
        try:
            date_obj = datetime.strptime(date_str, "%d.%m.%Y").strftime("%Y-%m-%d")
        except ValueError:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Некорректный формат даты. Используйте ДД.ММ.ГГГГ"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        # Добавляем поощерение в базу данных
        add_encouragement(self.selected_student_id, encouragement_type, reason, issued_by, date_obj, order_number)

        # Обновляем таблицу с поощерениями
        self.update_encouragements_table(self.selected_student_id)

        # Очищаем поля ввода
        self.encouragement_type_field.value = ""
        self.reason_field.value = ""
        self.issued_by_field.value = ""
        self.date_field.value = ""
        self.order_number_field.value = ""

        self.page.snack_bar = ft.SnackBar(content=ft.Text("Поощерение успешно добавлено"))
        self.page.snack_bar.open = True
        self.page.update()

    def update_encouragements_table(self, student_id):
        # Получаем поощерения для выбранного курсанта
        penalties = get_encouragements_by_student(student_id)

        # Очищаем таблицу и добавляем взыскания
        self.penalties_table.rows = []
        for penalty in penalties:
            # Преобразуем дату из ГГГГ-ММ-ДД в ДД.ММ.ГГГГ для отображения
            date_display = datetime.strptime(penalty[3], "%Y-%m-%d").strftime("%d.%m.%Y")
            self.penalties_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(penalty[0])),  # Тип взыскания
                        ft.DataCell(ft.Text(penalty[1])),  # За что
                        ft.DataCell(ft.Text(penalty[2])),  # От кого
                        ft.DataCell(ft.Text(date_display)),  # Дата
                        ft.DataCell(ft.Text(penalty[4])),  # Номер приказа
                    ]
                )
            )

        self.page.update()

    def back_click(self, e):
        self.page.controls.clear()
        self.page.add(KadriWorkPage(self.page))
        self.page.update()

class PenaltyWorkPage(ft.Column):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.scroll = True
        self.expand = True

        # Поле для ввода ФИО курсанта с автодополнением
        self.student_search_field = ft.TextField(
            label="Введите ФИО курсанта",
            width=500,
            on_change=self.update_student_dropdown
        )

        # Выпадающий список для отображения найденных курсантов
        self.student_dropdown = ft.Dropdown(
            width=500,
            options=[],
            visible=False,
            on_change=self.select_student
        )

        # Поля для ввода данных о взыскании
        self.penalty_type_field = ft.Dropdown(
            label="Вид взыскания", 
            options=[
                ft.dropdown.Option("Грубый дисциплинарный проступок"),
                ft.dropdown.Option("Строгий выговор"),
                ft.dropdown.Option("Выговор")
            ],
            width=500)
        self.reason_field = ft.TextField(label="Основание применения взскания", width=500)
        self.date_reason_field = ft.TextField(label="Когда совершен проступок(ДД.ММ.ГГГГ)", width=500)
        self.issued_by_field = ft.Dropdown(
            label="Кем применено",
            options= [
                ft.dropdown.Option("Начальник академии"),
                ft.dropdown.Option("Заместитель начальника академии"),
                ft.dropdown.Option("Начальник факультета"),
                ft.dropdown.Option("Заместитель начальника факультета"),
                ft.dropdown.Option("Начальник курса")
            ],
            width=500)
        self.date_field = ft.TextField(label="Дата применения (ДД.ММ.ГГГГ)", width=245)
        self.order_number_field = ft.TextField(label="Номер приказа", width=250)
        self.date_order_field = ft.Row([self.date_field, self.order_number_field], spacing=5)
        # Кнопка для добавления взыскания
        self.add_penalty_button = ft.ElevatedButton("Добавить взыскание", on_click=self.add_penalty_click)

        # Таблица для отображения взысканий
        self.penalties_table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Вид взыскания")),
                ft.DataColumn(ft.Text("Основание применения взыскания")),
                ft.DataColumn(ft.Text("Когда совершен проступок")),
                ft.DataColumn(ft.Text("Кем применено")),
                ft.DataColumn(ft.Text("Дата применения")),
                ft.DataColumn(ft.Text("Номер приказа")),
            ],
            rows=[]
        )

        # Кнопка для возврата на главную страницу
        self.back_button = ft.ElevatedButton("Назад", on_click=self.back_click)

        self.controls = [
            ft.Text("Добавление взысканий", size=20, weight="bold"),
            self.student_search_field,
            self.student_dropdown,
            self.penalty_type_field,
            self.reason_field,
            self.date_reason_field,
            self.issued_by_field,
            self.date_order_field,
            self.add_penalty_button,
            ft.Divider(),
            self.penalties_table,
            self.back_button
        ]

        # Переменная для хранения выбранного курсанта
        self.selected_student_id = None

    def update_student_dropdown(self, e):
        search_text = self.student_search_field.value.strip()
        if search_text:
            # Ищем курсантов по части ФИО
            students = search_students_by_name_part(search_text)
            if students:
                # Обновляем опции выпадающего списка
                self.student_dropdown.options = [
                    ft.dropdown.Option(
                        text=f"{student[1]} {student[2]} {student[3]}",
                        key=str(student[0])  # Используем ID курсанта как ключ
                    )
                    for student in students
                ]
                self.student_dropdown.visible = True  # Показываем выпадающий список
            else:
                self.student_dropdown.options = []
                self.student_dropdown.visible = False  # Скрываем выпадающий список, если нет результатов
        else:
            # Если поле поиска пустое, очищаем список и скрываем его
            self.student_dropdown.options = []
            self.student_dropdown.visible = False

        self.page.update()

    def select_student(self, e):
        # Получаем выбранного курсанта из выпадающего списка
        selected_student_key = self.student_dropdown.value
        if selected_student_key:
            self.selected_student_id = int(selected_student_key)
            # Обновляем поле ввода текстом выбранного курсанта
            selected_student_text = next(
                option.text for option in self.student_dropdown.options
                if option.key == selected_student_key
            )
            self.student_search_field.value = selected_student_text
            self.student_dropdown.visible = False  # Скрываем выпадающий список после выбора

            # Обновляем таблицу с взысканиями для выбранного курсанта
            self.update_penalties_table(self.selected_student_id)

            # Показываем сообщение о выборе курсанта
            self.page.snack_bar = ft.SnackBar(content=ft.Text(f"Выбран курсант: {selected_student_text}"))
            self.page.snack_bar.open = True
            self.page.update()

    def add_penalty_click(self, e):
        if not self.selected_student_id:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Выберите курсанта"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        
        penalty_type = self.penalty_type_field.value
        reason = self.reason_field.value
        date_reason = self.date_reason_field.value
        issued_by = self.issued_by_field.value
        date_str = self.date_field.value
        order_number = self.order_number_field.value

        if not date_str or not penalty_type or not issued_by or not reason:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Заполните все поля"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        # Преобразуем дату из ДД.ММ.ГГГГ в ГГГГ-ММ-ДД
        try:
            date_obj = datetime.strptime(date_str, "%d.%m.%Y").strftime("%Y-%m-%d")
        except ValueError:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Некорректный формат даты. Используйте ДД.ММ.ГГГГ"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        # Добавляем взыскание в базу данных
        add_penalty(self.selected_student_id, penalty_type, reason, date_reason, issued_by, date_obj, order_number)

        # Обновляем таблицу с взысканиями
        self.update_penalties_table(self.selected_student_id)

        # Очищаем поля ввода
        self.penalty_type_field.value = ""
        self.reason_field.value = ""
        self.date_reason_field.value = ""
        self.issued_by_field.value = ""
        self.date_field.value = ""
        self.order_number_field.value = ""

        self.page.snack_bar = ft.SnackBar(content=ft.Text("Взыскание успешно добавлено"))
        self.page.snack_bar.open = True
        self.page.update()

    def update_penalties_table(self, student_id):
        # Получаем взыскания для выбранного курсанта
        penalties = get_penalties_by_student(student_id)

        # Очищаем таблицу и добавляем взыскания
        self.penalties_table.rows = []
        for penalty in penalties:
            # Преобразуем дату из ГГГГ-ММ-ДД в ДД.ММ.ГГГГ для отображения
            date = datetime.strptime(penalty[4], "%Y-%m-%d").strftime("%d.%m.%Y")
            date_reason = datetime.strptime(penalty[2], "%Y-%m-%d").strftime("%d.%m.%Y")
            self.penalties_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(penalty[0])),
                        ft.DataCell(ft.Text(penalty[1])),
                        ft.DataCell(ft.Text(date_reason)),
                        ft.DataCell(ft.Text(penalty[3])),
                        ft.DataCell(ft.Text(date)),
                        ft.DataCell(ft.Text(penalty[5])),
                    ]
                )
            )

        self.page.update()

    def back_click(self, e):
        self.page.controls.clear()
        self.page.add(KadriWorkPage(self.page))
        self.page.update()

class PositionChangePage(ft.Column):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.scroll = True
        self.expand = True

        # Поле для ввода ФИО курсанта с автодополнением
        self.student_search_field = ft.TextField(
            label="Введите ФИО курсанта",
            width=300,
            on_change=self.update_student_dropdown
        )

        # Выпадающий список для отображения найденных курсантов
        self.student_dropdown = ft.Dropdown(
            width=300,
            options=[],  # Начально пустой список
            visible=False,  # Скрыт по умолчанию
            on_change=self.select_student
        )

        # Поля для ввода данных о должности
        self.position_field = ft.Dropdown(
            label="Должность",
            options=[
                ft.dropdown.Option("Заместитель командира взвода"),
                ft.dropdown.Option("Командир 1 отделения"),
                ft.dropdown.Option("Командир 2 отделения"),
                ft.dropdown.Option("Командир 3 отделения")
            ], 
            width=300)
        
        self.date_field = ft.TextField(label="Дата (ДД.ММ.ГГГГ)", width=300)
        self.assigned_by_field = ft.Dropdown(
            label="Кем присвоено",
            options=[
                ft.dropdown.Option("НВМедА")
            ], 
            width=300)

        self.order_number_field = ft.TextField(label="Номер приказа", width=300)

        # Кнопка для изменения должности
        self.change_position_button = ft.ElevatedButton("Изменить должность", on_click=self.change_position_click)

        # Таблица для отображения истории изменений должностей
        self.position_history_table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("Дата")),
                ft.DataColumn(ft.Text("Должность")),
                ft.DataColumn(ft.Text("Кем присвоено")),
                ft.DataColumn(ft.Text("Номер приказа")),
            ],
            rows=[]
        )

        # Кнопка для возврата на главную страницу
        self.back_button = ft.ElevatedButton("Назад", on_click=self.back_click)

        self.controls = [
            ft.Text("Изменение должности", size=20, weight="bold"),
            self.student_search_field,
            self.student_dropdown,
            self.position_field,
            self.date_field,
            self.assigned_by_field,
            self.order_number_field,
            self.change_position_button,
            ft.Divider(),
            self.position_history_table,
            self.back_button
        ]

        # Переменная для хранения выбранного курсанта
        self.selected_student_id = None

    def update_student_dropdown(self, e):
        search_text = self.student_search_field.value.strip()
        if search_text:
            # Ищем курсантов по части ФИО
            students = search_students_by_name_part(search_text)
            if students:
                # Обновляем опции выпадающего списка
                self.student_dropdown.options = [
                    ft.dropdown.Option(
                        text=f"{student[1]} {student[2]} {student[3]}",
                        key=str(student[0])  # Используем ID курсанта как ключ
                    )
                    for student in students
                ]
                self.student_dropdown.visible = True  # Показываем выпадающий список
            else:
                self.student_dropdown.options = []
                self.student_dropdown.visible = False  # Скрываем выпадающий список, если нет результатов
        else:
            # Если поле поиска пустое, очищаем список и скрываем его
            self.student_dropdown.options = []
            self.student_dropdown.visible = False

        self.page.update()

    def select_student(self, e):
        # Получаем выбранного курсанта из выпадающего списка
        selected_student_key = self.student_dropdown.value
        if selected_student_key:
            self.selected_student_id = int(selected_student_key)
            # Обновляем поле ввода текстом выбранного курсанта
            selected_student_text = next(
                option.text for option in self.student_dropdown.options
                if option.key == selected_student_key
            )
            self.student_search_field.value = selected_student_text
            self.student_dropdown.visible = False  # Скрываем выпадающий список после выбора

            # Обновляем таблицу с историей изменений должностей для выбранного курсанта
            self.update_position_history_table(self.selected_student_id)

            # Показываем сообщение о выборе курсанта
            self.page.snack_bar = ft.SnackBar(content=ft.Text(f"Выбран курсант: {selected_student_text}"))
            self.page.snack_bar.open = True
            self.page.update()

    def change_position_click(self, e):
        if not self.selected_student_id:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Выберите курсанта"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        position = self.position_field.value
        date_str = self.date_field.value
        assigned_by = self.assigned_by_field.value
        order_number = self.order_number_field.value

        if not position or not date_str or not assigned_by or not order_number:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Заполните все поля"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        # Преобразуем дату из ДД.ММ.ГГГГ в ГГГГ-ММ-ДД
        try:
            date_obj = datetime.strptime(date_str, "%d.%m.%Y").strftime("%Y-%m-%d")
        except ValueError:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Некорректный формат даты. Используйте ДД.ММ.ГГГГ"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        # Добавляем запись об изменении должности в базу данных
        query = """
        INSERT INTO position_history (student_id, position, date, assigned_by, order_number)
        VALUES (?, ?, ?, ?, ?)
        """
        execute_query(query, (self.selected_student_id, position, date_obj, assigned_by, order_number))

        # Обновляем таблицу с историей изменений должностей
        self.update_position_history_table(self.selected_student_id)

        # Очищаем поля ввода
        self.position_field.value = ""
        self.date_field.value = ""
        self.assigned_by_field.value = ""
        self.order_number_field.value = ""

        self.page.snack_bar = ft.SnackBar(content=ft.Text("Должность успешно изменена"))
        self.page.snack_bar.open = True
        self.page.update()

    def update_position_history_table(self, student_id):
        # Получаем историю изменений должностей для курсанта
        query = "SELECT date, position, assigned_by, order_number FROM position_history WHERE student_id = ?"
        history = execute_query(query, (student_id,), fetch=True)

        # Очищаем таблицу и добавляем записи
        self.position_history_table.rows = []
        for record in history:
            # Преобразуем дату из ГГГГ-ММ-ДД в ДД.ММ.ГГГГ для отображения
            date_display = datetime.strptime(record[0], "%Y-%m-%d").strftime("%d.%m.%Y")
            self.position_history_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(date_display)),  # Дата
                        ft.DataCell(ft.Text(record[1])),  # Должность
                        ft.DataCell(ft.Text(record[2])),  # Кем присвоено
                        ft.DataCell(ft.Text(record[3])),  # Номер приказа
                    ]
                )
            )

        self.page.update()

    def back_click(self, e):
        self.page.controls.clear()
        self.page.add(KadriWorkPage(self.page))
        self.page.update()

class StudiWorkPage(ft.Column):
    def __init__(self, page):
        super().__init__()
        self.page = page            
        self.back_button = ft.ElevatedButton("Назад", on_click=self.back_click)

        self.controls = [
            ft.Text("Учебная работа", size=20, weight="bold"),
            self.back_button    
        ]

    # Обработчик нажатия кнопки "Назад" 
    def back_click(self, e):
        self.page.controls.clear()
        self.page.add(KantslerApp(self.page))
        self.page.update()

class VprWorkPage(ft.Column):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.scroll = True
        self.expand = True

        # Кнопка для возврата на главную страницу
        self.back_button = ft.ElevatedButton("Назад", on_click=self.back_click)

        self.controls = [
            ft.Text("Военно-политическая работа", size=20, weight="bold"),
            self.back_button
        ]

    # Обработчик нажатия кнопки "Назад"
    def back_click(self, e):
        self.page.controls.clear()
        self.page.add(KantslerApp(self.page))
        self.page.update()

class SessionResultsPage(ft.Column):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.scroll = True
        self.expand = True

        # Поле для ввода группы с автодополнением
        self.group_search_field = ft.TextField(
            label="Введите название группы",
            width=300,
            on_change=self.update_group_dropdown
        )

        # Выпадающий список для отображения найденных групп
        self.group_dropdown = ft.Dropdown(
            width=300,
            options=[],  # Начально пустой список
            visible=False,  # Скрыт по умолчанию
            on_change=self.select_group
        )

        # Поле для ввода предмета с автодополнением
        self.subject_search_field = ft.TextField(
            label="Введите название предмета",
            width=300,
            on_change=self.update_subject_dropdown
        )

        # Выпадающий список для отображения найденных предметов
        self.subject_dropdown = ft.Dropdown(
            width=300,
            options=[],  # Начально пустой список
            visible=False,  # Скрыт по умолчанию
            on_change=self.select_subject
        )

        # Поля для выбора даты, номера ведомости и семестра
        self.date_field = ft.TextField(label="Дата (ДД.ММ.ГГГГ)", width=300)
        self.statement_number_field = ft.TextField(label="Номер ведомости", width=300)
        self.statement_tip_field = ft.Dropdown(
            label="Тип ведомости",
            options=[
                ft.dropdown.Option("Первая"),
                ft.dropdown.Option("Повторная 1"),
                ft.dropdown.Option("Повторная 2"),
                ft.dropdown.Option("Индивидуальная")
            ],
            width=300
        )
        self.semester_field = ft.Dropdown(
            label="Семестр", 
            options=[ft.dropdown.Option(str(i)) for i in range(1, 13)], 
            width=300
        )
        self.show_students_button = ft.ElevatedButton("Выставить оценки", on_click=self.show_students_click)

        self.students_table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("№")),
                ft.DataColumn(ft.Text("ФИО")),
                ft.DataColumn(ft.Text("Присутствие")),
                ft.DataColumn(ft.Text("Оценка")),
            ],
            rows=[],
            data_row_min_height=55
        )

        # Кнопка для сохранения результатов
        self.save_button = ft.ElevatedButton("Сохранить", on_click=self.save_results_click)
        self.back_button = ft.ElevatedButton("Назад", on_click=self.back_click)

        self.controls = [
            ft.Text("Результаты сессии", size=20, weight="bold"),
            self.group_search_field,
            self.group_dropdown,
            self.subject_search_field,
            self.subject_dropdown,
            self.date_field,
            self.statement_number_field,
            self.statement_tip_field,
            self.semester_field,
            self.show_students_button,
            ft.Divider(),
            self.students_table,
            ft.Row([self.save_button, self.back_button])
        ]

        # Переменная для хранения выбранной группы
        self.selected_group = None
        # Переменная для хранения выбранного предмета
        self.selected_subject = None

    def update_group_dropdown(self, e):
        search_text = self.group_search_field.value.strip()
        if search_text:
            # Ищем группы по части названия
            groups = self.get_groups_by_name_part(search_text)
            if groups:
                # Обновляем опции выпадающего списка
                self.group_dropdown.options = [
                    ft.dropdown.Option(group) for group in groups
                ]
                self.group_dropdown.visible = True  # Показываем выпадающий список
            else:
                self.group_dropdown.options = []
                self.group_dropdown.visible = False  # Скрываем выпадающий список, если нет результатов
        else:
            # Если поле поиска пустое, очищаем список и скрываем его
            self.group_dropdown.options = []
            self.group_dropdown.visible = False

        self.page.update()

    def select_group(self, e):
        # Получаем выбранную группу из выпадающего списка
        selected_group = self.group_dropdown.value
        if selected_group:
            self.selected_group = selected_group
            # Обновляем поле ввода текстом выбранной группы
            self.group_search_field.value = selected_group
            self.group_dropdown.visible = False  # Скрываем выпадающий список после выбора

            # Показываем сообщение о выборе группы
            self.page.snack_bar = ft.SnackBar(content=ft.Text(f"Выбрана группа: {selected_group}"))
            self.page.snack_bar.open = True
            self.page.update()

    def update_subject_dropdown(self, e):
        search_text = self.subject_search_field.value.strip()
        if search_text:
            # Ищем предметы по части названия
            subjects = get_subjects_by_name_part(search_text)
            if subjects:
                # Обновляем опции выпадающего списка
                self.subject_dropdown.options = [
                    ft.dropdown.Option(subject[1]) for subject in subjects
                ]
                self.subject_dropdown.visible = True  # Показываем выпадающий список
            else:
                self.subject_dropdown.options = []
                self.subject_dropdown.visible = False  # Скрываем выпадающий список, если нет результатов
        else:
            # Если поле поиска пустое, очищаем список и скрываем его
            self.subject_dropdown.options = []
            self.subject_dropdown.visible = False

        self.page.update()

    def select_subject(self, e):
        # Получаем выбранный предмет из выпадающего списка
        selected_subject = self.subject_dropdown.value
        if selected_subject:
            self.selected_subject = selected_subject
            # Обновляем поле ввода текстом выбранного предмета
            self.subject_search_field.value = selected_subject
            self.subject_dropdown.visible = False  # Скрываем выпадающий список после выбора

            # Показываем сообщение о выборе предмета
            self.page.snack_bar = ft.SnackBar(content=ft.Text(f"Выбран предмет: {selected_subject}"))
            self.page.snack_bar.open = True
            self.page.update()

    def get_groups_by_name_part(self, search_text):
        # Получаем список групп, которые содержат введенный текст
        query = "SELECT DISTINCT o_group_name FROM students WHERE o_group_name LIKE ?"
        groups = execute_query(query, (f"%{search_text}%",), fetch=True)
        return [group[0] for group in groups]

    def show_students_click(self, e):
        if not self.selected_group:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Выберите группу"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        if not self.selected_subject:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Выберите предмет"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        statement_tip = self.statement_tip_field.value
        semester = self.semester_field.value

        if not statement_tip or not semester:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Заполните все поля"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        # Получаем список курсантов выбранной группы
        query = "SELECT id, o_surname, o_name, o_lastname FROM students WHERE o_group_name = ?"
        students = execute_query(query, (self.selected_group,), fetch=True)

        # Очищаем таблицу
        self.students_table.rows = []

        # В зависимости от типа ведомости фильтруем студентов
        if statement_tip == "Первая":
            # Показываем всех студентов
            filtered_students = students
        elif statement_tip == "Повторная 1":
            # Показываем только тех, кто получил 2 или не присутствовал на экзамене по первой ведомости
            filtered_students = []
            for student in students:
                student_id = student[0]
                query = """
                SELECT grade, attendance 
                FROM session_results 
                WHERE student_id = ? 
                AND subject = ? 
                AND semester = ?
                AND statement_tip = 'Первая'
                """
                result = execute_query(query, (student_id, self.selected_subject, semester), fetch=True)
                if result and (result[0][0] == "2" or result[0][1] == "Отсутствовал"):
                    filtered_students.append(student)
        elif statement_tip == "Повторная 2":
            # Показываем только тех, кто получил 2 или не присутствовал на экзамене по первой и повторной 1 ведомости
            filtered_students = []
            for student in students:
                student_id = student[0]
                query = """
                SELECT grade, attendance 
                FROM session_results 
                WHERE student_id = ? 
                AND subject = ? 
                AND semester = ? 
                AND (statement_tip = 'Первая' OR statement_tip = 'Повторная 1')
                """
                result = execute_query(query, (student_id, self.selected_subject, semester), fetch=True)
                if result and all((r[0] == "2" or r[1] == "Отсутствовал") for r in result):
                    filtered_students.append(student)
        elif statement_tip == "Индивидуальная":
            # Показываем всех студентов, но добавляем колонку с чекбоксами
            filtered_students = students
        else:
            filtered_students = []

        # Добавляем студентов в таблицу
        for i, student in enumerate(filtered_students):
            attendance_dropdown = ft.Dropdown(
                options=[
                    ft.dropdown.Option("Присутствовал"),
                    ft.dropdown.Option("Отсутствовал")
                ],
                value="Присутствовал"
            )
            grade_dropdown = ft.Dropdown(
                options=[
                    ft.dropdown.Option("5"),
                    ft.dropdown.Option("4"),
                    ft.dropdown.Option("3"),
                    ft.dropdown.Option("2"),
                    ft.dropdown.Option("неявка")
                ],
                value="5"
            )

            # Если тип ведомости "Индивидуальная", добавляем чекбокс
            if statement_tip == "Индивидуальная":
                checkbox = ft.Checkbox(value=False)
                row_cells = [
                    ft.DataCell(ft.Text(str(i + 1))),  # Номер по порядку
                    ft.DataCell(ft.Text(f"{student[1]} {student[2]} {student[3]}")),  # ФИО
                    ft.DataCell(ft.Container(attendance_dropdown, width=150)),  # Присутствие
                    ft.DataCell(ft.Container(grade_dropdown, width=100)),  # Оценка
                    ft.DataCell(checkbox)  # Чекбокс
                ]
            else:
                row_cells = [
                    ft.DataCell(ft.Text(str(i + 1))),  # Номер по порядку
                    ft.DataCell(ft.Text(f"{student[1]} {student[2]} {student[3]}")),  # ФИО
                    ft.DataCell(ft.Container(attendance_dropdown, width=150)),  # Присутствие
                    ft.DataCell(ft.Container(grade_dropdown, width=100)),  # Оценка
                ]

            self.students_table.rows.append(ft.DataRow(cells=row_cells))

        # Если тип ведомости "Индивидуальная", добавляем колонку с чекбоксами
        if statement_tip == "Индивидуальная":
            self.students_table.columns.append(ft.DataColumn(ft.Text("Выбрать")))
        else:
            # Убираем колонку с чекбоксами, если она была добавлена ранее
            if len(self.students_table.columns) > 4:
                self.students_table.columns.pop()

        self.page.update()

    def save_results_click(self, e):
        if not self.selected_group:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Выберите группу"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        if not self.selected_subject:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Выберите предмет"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        date_str = self.date_field.value
        statement_number = self.statement_number_field.value
        statement_tip = self.statement_tip_field.value
        semester = self.semester_field.value

        if not date_str or not statement_number or not semester or not statement_tip:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Заполните все поля"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        # Преобразуем дату из ДД.ММ.ГГГГ в ГГГГ-ММ-ДД
        try:
            date_obj = datetime.strptime(date_str, "%d.%m.%Y").strftime("%Y-%m-%d")
        except ValueError:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Некорректный формат даты. Используйте ДД.ММ.ГГГГ"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        # Сохраняем результаты для каждого курсанта
        for row in self.students_table.rows:
            student_name = row.cells[1].content.value  # Получаем ФИО курсанта

            # Если тип ведомости "Индивидуальная", проверяем чекбокс
            if statement_tip == "Индивидуальная":
                checkbox = row.cells[4].content.value  # Получаем значение чекбокса
                if not checkbox:  # Если чекбокс не отмечен, пропускаем студента
                    continue

            # Извлекаем Dropdown из Container
            attendance_container = row.cells[2].content
            attendance_dropdown = attendance_container.content  # Получаем Dropdown для присутствия

            grade_container = row.cells[3].content
            grade_dropdown = grade_container.content  # Получаем Dropdown для оценки

            attendance = attendance_dropdown.value  # Присутствие
            grade = grade_dropdown.value  # Оценка

            # Получаем ID курсанта по ФИО
            query = "SELECT id FROM students WHERE o_surname || ' ' || o_name || ' ' || o_lastname = ?"
            student_id = execute_query(query, (student_name,), fetch=True)
            if student_id:
                student_id = student_id[0][0]

                # Проверяем, есть ли уже запись с таким же номером и типом ведомости для этого курсанта и предмета
                check_query = """
                SELECT COUNT(*) 
                FROM session_results 
                WHERE student_id = ? 
                AND subject = ? 
                AND statement_number = ?
                AND statement_tip = ?
                """
                count = execute_query(check_query, (student_id, self.selected_subject, statement_number, statement_tip), fetch=True)
                if count and count[0][0] > 0:
                    # Если запись уже существует, пропускаем сохранение и выводим сообщение
                    self.page.snack_bar = ft.SnackBar(content=ft.Text(f"Уже есть запись с таким номером и типом ведомости по предмету {self.selected_subject}"))
                    self.page.snack_bar.open = True
                    self.page.update()
                    continue

                # Если записи нет, сохраняем результат
                query = """
                INSERT INTO session_results (group_name, subject, date, statement_number, statement_tip, student_id, attendance, grade, semester)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """
                execute_query(query, (self.selected_group, self.selected_subject, date_obj, statement_number, statement_tip, student_id, attendance, grade, semester))

        self.page.snack_bar = ft.SnackBar(content=ft.Text("Результаты успешно сохранены"))
        self.page.snack_bar.open = True
        self.page.update()

    def back_click(self, e):
        self.page.controls.clear()
        self.page.add(KantslerApp(self.page))
        self.page.update()

class PremiaWorkPage(ft.Column):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.scroll = True
        self.expand = True

        # Поля для выбора курса, дат и семестра
        self.course_dropdown = ft.Dropdown(
            label="Выберите курс",
            options=[ft.dropdown.Option(str(i)) for i in range(2021, 2026)],  # Предположим, что курсов 5
            width=300
        )
        self.start_date_field = ft.TextField(label="Дата начала (ДД.ММ.ГГГГ)", width=300)
        self.end_date_field = ft.TextField(label="Дата окончания (ДД.ММ.ГГГГ)", width=300)
        self.semester_dropdown = ft.Dropdown(
            label="Выберите семестр",
            options=[ft.dropdown.Option(str(i)) for i in range(1, 13)],  # Предположим, что семестров 12
            width=300
        )
        self.show_results_button = ft.ElevatedButton("Показать результаты", on_click=self.show_results_click)

        # Кнопка для экспорта в Excel
        self.export_button = ft.ElevatedButton("Экспорт в Excel", on_click=self.export_to_excel)

        # Таблица для отображения результатов
        self.results_table = ft.DataTable(
            columns=[
                ft.DataColumn(ft.Text("№")),
                ft.DataColumn(ft.Text("Воинское звание")),
                ft.DataColumn(ft.Text("ФИО")),
                ft.DataColumn(ft.Text("Личный номер")),
                ft.DataColumn(ft.Text("Должность")),
                ft.DataColumn(ft.Text("Наличие взыскания")),
                ft.DataColumn(ft.Text("Результат сессии")),
                ft.DataColumn(ft.Text("Размер премии")),
                ft.DataColumn(ft.Text("Причина изменения премии")),  # Новая колонка
            ],
            rows=[]
        )

        # Кнопка для возврата на главную страницу
        self.back_button = ft.ElevatedButton("Назад", on_click=self.back_click)

        self.controls = [
            ft.Text("Премии", size=20, weight="bold"),
            self.course_dropdown,
            self.start_date_field,
            self.end_date_field,
            self.semester_dropdown,
            self.show_results_button,
            self.export_button,  # Добавляем кнопку экспорта
            ft.Divider(),
            self.results_table,
            self.back_button
        ]

    def show_results_click(self, e):
        course = self.course_dropdown.value
        start_date_str = self.start_date_field.value
        end_date_str = self.end_date_field.value
        semester = self.semester_dropdown.value

        if not course or not start_date_str or not end_date_str or not semester:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Заполните все поля"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        # Преобразуем даты из DD.MM.YYYY в YYYY-MM-DD
        try:
            start_date = datetime.strptime(start_date_str, "%d.%m.%Y").strftime("%Y-%m-%d")
            end_date = datetime.strptime(end_date_str, "%d.%m.%Y").strftime("%Y-%m-%d")
        except ValueError:
            self.page.snack_bar = ft.SnackBar(content=ft.Text("Некорректный формат даты. Используйте ДД.ММ.ГГГГ"))
            self.page.snack_bar.open = True
            self.page.update()
            return

        # Получаем список курсантов выбранного курса
        query = "SELECT id, o_surname, o_name, o_lastname, ld_vb_personal_number, ld_vb_rank_rank, ld_vb_post_post FROM students WHERE o_course = ?"
        students = execute_query(query, (course,), fetch=True)

        # Очищаем таблицу и добавляем результаты
        self.results_table.rows = []
        for i, student in enumerate(students):
            student_id = student[0]
            full_name = f"{student[1]} {student[2]} {student[3]}"
            personal_number = student[4]
            rank = student[5]
            post = student[6]

            # Получаем последнюю должность из таблицы position_history
            position_query = """
            SELECT position, date, order_number 
            FROM position_history 
            WHERE student_id = ? 
            ORDER BY date DESC 
            LIMIT 1
            """
            position_result = execute_query(position_query, (student_id,), fetch=True)
            last_position = position_result[0] if position_result else None

            if last_position[0] == "Заместитель командира взвода":
                formated_post = "заместителя командира взвода"
            elif last_position[0] == "Командир 1 отделения":
                formated_post = "командира 1 отделения"
            elif last_position[0] == "Командир 2 отделения":
                formated_post = "командира 2 отделения"
            elif last_position[0] == "Командир 3 отделения":
                formated_post = "командира 3 отделения"

            # Получаем взыскания для курсанта за выбранный период
            penalties_query = """
            SELECT penalty_type, issued_by, date
            FROM penalties 
            WHERE student_id = ? 
            AND date BETWEEN ? AND ?
            """
            penalties = execute_query(penalties_query, (student_id, start_date, end_date), fetch=True)

            # Формируем текст с выговорами
            penalty_text = ", ".join([f"{p[0]} от {p[1]} (от {datetime.strptime(p[2], '%Y-%m-%d').strftime('%d.%m.%Y')})" for p in penalties]) if penalties else "Нет"

            # Получаем результаты сессии для выбранного семестра, учитывая только последнюю оценку по каждому предмету
            session_query = """
            SELECT subject, grade
            FROM (
                SELECT subject, grade, date,
                    ROW_NUMBER() OVER (PARTITION BY subject ORDER BY date DESC) as rn
                FROM session_results
                WHERE student_id = ? AND semester = ?
            ) AS latest_grades
            WHERE rn = 1
            """
            session_results = execute_query(session_query, (student_id, semester), fetch=True)

            # Если есть результаты, берем минимальную оценку из последних оценок
            if session_results:
                grades = [result[1] for result in session_results]
                min_grade = min(grades)
            else:
                min_grade = None

            # Определяем результат сессии
            if min_grade == "2":
                session_result = "неудовлетворительно"
            elif min_grade == "3":
                session_result = "удовлетворительно"
            elif min_grade == "4":
                session_result = "хорошо"
            elif min_grade == "5":
                session_result = "отлично"
            else:
                session_result = "нет данных"

            # Определяем размер премии и причину изменения
            premia_size = 0
            premia_reason = ""

            if min_grade == "2":
                premia_size = 1
                premia_reason = "Неудовлетворительный результат сессии"
            elif penalties:
                premia_size = 1
                premia_reason = "Наличие дисциплинарного взыскания"
            elif last_position and last_position[0].lower() not in ["курсант", "слушатель"]:
                premia_size = 25
                premia_reason = f"Занимает должность {formated_post} (приказ НВМедА № {last_position[2]} от {datetime.strptime(last_position[1], '%Y-%m-%d').strftime('%d.%m.%Y')}г.)"
            elif session_result == "неудовлетворительно":
                premia_size = 1
            elif session_result == "удовлетворительно":
                premia_size = 5
            elif session_result == "хорошо":
                premia_size = 15
            elif session_result == "отлично":
                premia_size = 25

            # Добавляем строку в таблицу
            self.results_table.rows.append(
                ft.DataRow(
                    cells=[
                        ft.DataCell(ft.Text(str(i + 1))),  # Номер по порядку
                        ft.DataCell(ft.Text(rank)),  # Воинское звание
                        ft.DataCell(ft.Text(full_name)),  # ФИО
                        ft.DataCell(ft.Text(personal_number)),  # Личный номер
                        ft.DataCell(ft.Text(post)),  # Должность
                        ft.DataCell(ft.Text(penalty_text)),  # Наличие взыскания
                        ft.DataCell(ft.Text(session_result)),  # Результат сессии
                        ft.DataCell(ft.Text(str(premia_size))),  # Размер премии
                        ft.DataCell(ft.Text(premia_reason)),  # Причина изменения премии
                    ]
                )
            )

        self.page.update()

    def export_to_excel(self, e):
        # Собираем данные из таблицы
        data = []
        for row in self.results_table.rows:
            data.append([cell.content.value for cell in row.cells])

        # Создаем DataFrame из данных
        df = pd.DataFrame(data, columns=[
            "№", "Воинское звание", "ФИО", "Личный номер", "Должность", 
            "Наличие взыскания", "Результат сессии", "Размер премии", "Причина изменения премии"
        ])

        # Используем tkinter для выбора пути сохранения файла
        root = Tk()
        root.withdraw()  # Скрываем основное окно tkinter
        root.attributes('-topmost', True)  # Окно поверх всех окон
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            title="Сохранить файл как"
        )

        if file_path:
            # Сохраняем DataFrame в Excel
            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name="Премии")
                worksheet = writer.sheets["Премии"]

                # Настраиваем ширину столбцов в зависимости от содержимого
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = get_column_letter(column[0].column)  # Получаем букву столбца
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(str(cell.value))
                        except:
                            pass
                    adjusted_width = (max_length + 2) * 1.2  # Добавляем небольшой отступ
                    worksheet.column_dimensions[column_letter].width = adjusted_width

            self.page.snack_bar = ft.SnackBar(content=ft.Text(f"Файл сохранен: {file_path}"))
            self.page.snack_bar.open = True
            self.page.update()

    def back_click(self, e):
        self.page.controls.clear()
        self.page.add(KantslerApp(self.page))
        self.page.update()