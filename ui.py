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

        self.back_button = ft.ElevatedButton("Назад", on_click=self.back_click)

        self.surname = ft.TextField(label="Фамилия", width=300)
        self.name = ft.TextField(label="Имя", width=300)
        self.lastname = ft.TextField(label="Отчество", width=300)
        self.course = ft.TextField(label="Курс набора", width=300)
        self.group_name = ft.TextField(label="Группа", width=300)
        self.personal_number = ft.TextField(label="Личный номер", width=300)
        self.gender = ft.Dropdown(
            label="Пол",
            options=[
                ft.dropdown.Option("Мужской"),
                ft.dropdown.Option("Женский")
            ]
        )
        self.age = ft.TextField(label="Возраст", width=300)
        self.birth_date = ft.TextField(label="Дата рождения", width=300)
        self.birth_place = ft.TextField(label="Место рождения", width=300)
        self.citizenship = ft.TextField(label="Гражданство", width=300)
        self.nationality = ft.TextField(label="Национальность", width=300)
        self.religion = ft.TextField(label="Вероисповедание", width=300)
        self.marital_status = ft.TextField(label="Семейное положение", width=300)
        self.residence_place = ft.TextField(label="Место жительства", width=300)
        self.phone_number = ft.TextField(label="Номер телефона", width=300)
        self.email = ft.TextField(label="Электронная почта", width=300)
        

        o_info = ft.ExpansionTile(
                title=ft.Text("Общие данные"),
                subtitle=ft.Text("Основная информация о курсанте"),
                affinity=ft.TileAffinity.LEADING,
                initially_expanded=True,
                collapsed_text_color=ft.colors.BLUE,
                text_color=ft.colors.BLUE,
                controls=[
                    self.surname,
                    self.name,
                    self.lastname,
                    self.course,
                    self.group_name,
                    self.personal_number,
                    self.gender,
                    self.age,
                    self.birth_date,
                    self.birth_place,
                    self.citizenship,
                    self.nationality,    
                    self.religion,
                    self.marital_status,
                    self.residence_place,
                    self.phone_number,
                    self.email
                ],
            )
        
        ld_info = ft.ExpansionTile(
                title=ft.Text("ExpansionTile 1"),
                subtitle=ft.Text("Trailing expansion arrow icon"),
                affinity=ft.TileAffinity.PLATFORM,
                initially_expanded=True,
                maintain_state=True,
                collapsed_text_color=ft.colors.RED,
                text_color=ft.colors.RED,
                controls=[
                    ft.ExpansionTile(
                    title=ft.Text("ExpansionTile 1/1"),
                    subtitle=ft.Text("Leading expansion arrow icon"),
                    affinity=ft.TileAffinity.LEADING,
                    initially_expanded=False,
                    collapsed_text_color=ft.colors.BLUE,
                    text_color=ft.colors.BLUE,
                    controls=[
                        ft.ListTile(title=ft.Text("This is sub-tile number 3")),
                        ft.ListTile(title=ft.Text("This is sub-tile number 4")),
                        ft.ListTile(title=ft.Text("This is sub-tile number 5")),
                    ],
                    ),
                ],
            )
        
        pvk_info = ft.ExpansionTile(
                title=ft.Text("ExpansionTile 4"),
                subtitle=ft.Text("Leading expansion arrow icon"),
                affinity=ft.TileAffinity.LEADING,
                initially_expanded=False,
                collapsed_text_color=ft.colors.BLUE,
                text_color=ft.colors.BLUE,
                controls=[
                    ft.ListTile(title=ft.Text("This is sub-tile number 3")),
                    ft.ListTile(title=ft.Text("This is sub-tile number 4")),
                    ft.ListTile(title=ft.Text("This is sub-tile number 5")),
                ],
            )
        
        self.controls = [
            ft.ListView(
                ft.Text("Добавление студента", size=20, weight="bold"),
                o_info,
                ld_info,
                pvk_info,
                self.back_button
            )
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

