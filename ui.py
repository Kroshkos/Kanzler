import flet as ft
from database import add_student, get_students, check_user, execute_query

# Страница входа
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
                    self.page.add(KantslerApp(self.page))
                else:
                    self.error_text.value = "Неверное имя пользователя или пароль"

            self.page.update()
        except Exception as ex:
            self.error_text.value = f"Произошла ошибка: {ex}"
            self.page.update()

# Основная страница приложения
class KantslerApp(ft.Column):
    def __init__(self, page):
        super().__init__()
        if page is None:
            raise ValueError("Page is null")
        self.page = page
        self.kadri_button = ft.ElevatedButton("Кадровая работа", width=300, on_click=self.kadri_work_click)
        self.studi_button = ft.ElevatedButton("Учебная работа", width=300, on_click=self.studi_work_click)
        self.vpr_button = ft.ElevatedButton("Военно-политическая работа", width=300, on_click=self.vpr_click)

        if self.kadri_button is None:
            raise ValueError("Kadri button is null")
        if self.studi_button is None:
            raise ValueError("Studi button is null")
        if self.vpr_button is None:
            raise ValueError("Vpr button is null")

        self.controls = [
            ft.Text("Главное меню", size=20, weight="bold"),
            self.kadri_button,
            self.studi_button,
            self.vpr_button,
            ft.Divider()
        ]


    # Обработчик нажатия кнопки "Кадровая работа"
    def kadri_work_click(self, e):
        if self.page:
            self.page.controls.clear()
            self.page.add(KadriWorkPage(self.page))
            self.page.update()

    # Обработчик нажатия кнопки "Учебная работа"
    def studi_work_click(self, e):
        self.page.controls.clear()
        self.page.add(StudiWorkPage(self.page))
        self.page.update()

    # Обработчик нажатия кнопки "Военно-политическая работа"
    def vpr_click(self, e):
        self.page.controls.clear()
        self.page.add(VprWorkPage(self.page))
        self.page.update()

# Страница "Кадровая работа"
class KadriWorkPage(ft.Column):
    def __init__(self, page):
        super().__init__()
        if page is None:
            raise ValueError("Page is null")
        self.page = page
        self.add_student_button = ft.ElevatedButton("Добавить студента", width=300, on_click=self.add_student_click)
        self.show_students_button = ft.ElevatedButton("Показать студентов", width=300, on_click=self.show_students_click)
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
            self.back_button
        ]

    # Обработчик нажатия кнопки "Добавить студента"
    def add_student_click(self, e):
        self.page.controls.clear()
        self.page.add(AddStudentPage(self.page))
        self.page.update()

    # Обработчик нажатия кнопки "Показать студентов"
    def show_students_click(self, e):
        self.page.controls.clear()
        self.page.add(ShowStudentsPage(self.page))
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
        self.o_residence_place = ft.TextField(label="Место жительства", width=910)
        self.o_phone_number = ft.TextField(label="Номер телефона", width=300)
        self.o_email = ft.TextField(label="Электронная почта", width=300)
        self.o_photo = ft.TextField(label="Фотография", width=300)
        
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
                            margin=ft.margin.only(bottom=10, top=10),  # Отступ снизу
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.o_course,
                                    self.o_group_name,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10),  # Отступ снизу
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
                            margin=ft.margin.only(bottom=10),  # Отступ снизу
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.o_place_of_birth,
                                ],
                            ),
                            margin=ft.margin.only(bottom=10),  # Отступ снизу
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
                            margin=ft.margin.only(bottom=10),  # Отступ снизу
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.o_marital_status,
                                    self.o_phone_number,
                                    self.o_email,
                                ],
                                spacing=5,
                            ),
                            margin=ft.margin.only(bottom=10),  # Отступ снизу
                        ),
                        ft.Container(
                            content=ft.Row(
                                controls=[
                                    self.o_residence_place,
                                ],
                            ),
                            margin=ft.margin.only(bottom=10),  # Отступ снизу
                        ),
                    ],
                ),
                
            ]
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
        self.ld_vb_post_post = ft.TextField(label="Должность", width= 300)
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
                            self.rd_other_info
                    ],
                ),
            ],
        )
    
        # Добавляем все элементы в Column
        self.controls = [
            ft.Text("Добавление курсанта", size=20, weight="bold"),
            o_info,
            ld_info,
            pvk_info,
            family_info,
            
            self.back_button
        ]

    # Обработчик нажатия кнопки "Назад"
    def back_click(self, e):
        self.page.controls.clear()
        self.page.add(KantslerApp(self.page))
        self.page.update()

# Страница "Показать студентов"
class ShowStudentsPage(ft.Column):
    def __init__(self, page):
        super().__init__()
        self.page = page
        self.back_button = ft.ElevatedButton("Назад", on_click=self.back_click)

        self.controls = [
            ft.Text("Список студентов", size=20, weight="bold"),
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


# Страница "Учебная работа"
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

# Страница "Военно-политическая работа"
class VprWorkPage(ft.Column):
    def __init__(self, page):
        super().__init__()
        self.page = page            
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

