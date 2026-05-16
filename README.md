# [Organizational structure](https://github.com/VictorVolkov7/org_structure_tt)


## Оглавление:

- [Технологии](#технологии)
- [Описание проекта](#Описание-проекта)
- [Архитектура и структура базы данных](#архитектура-и-структура-базы-данных)
- [Установка и запуск проекта](#установка-и-запуск-проекта)
- [Работа с API](#работа-с-api)
- [Автор](#Автор)


## Технологии:

- Python 3.14

С использованием библиотек/фреймворков:
- Django 6.0.5
- Django REST framework 3.17.1
- drf-spectacular 0.29.0
- PostgreSQL
- Docker + Docker Compose


## Описание проекта:

Backend-часть организационной структуры на базе Django и DRF.

1. Приложение реализует:
   - Создание подразделений
   - Создание сотрудников в подразделении
   - Получить подразделение
   - Перемещение подразделений в другое подразделение
   - Удаление подразделений
2. Особенности:
   - Получение подразделений с информацией о сотрудниках и подотделов в иерархическом стиле
   - Удаление подразделений двумя способами


## Архитектура и структура базы данных:

<table>
    <tr>
        <th>Модель</th>
        <th>Описание</th>
    </tr>
    <tr>
        <td>Department</td>
        <td>Подразделение. Содержит name, parent_id, created_at, updated_at</td>
    </tr>
    <tr>
        <td>Employee</td>
        <td>Сотрудник. Содержит department_id, full_name, position, hired_at, created_at, updated_at</td>
    </tr>
</table>

## Установка и запуск проекта

### Запуск проекта:

* Форкните/Клонируйте репозиторий и перейдите в него:
```
git clone https://github.com/VictorVolkov7/org_structure_tt.git
```

* Создайте и активируйте виртуальное окружение:
```
poetry shell
```
Установите зависимости:
```
poetry install
```

* Создайте **.env** файл в корневой папке проекта. В нем должны быть указаны переменные из файла **example.env**.
```ini
#Project settings
DEBUG=True
USE_DEBUG_TOOLBAR=True

# Django settings
DJANGO_SECRET_KEY=django_secret_key

# PostgreSQL settings
POSTGRES_DB=db_name
POSTGRES_USER=psql_username
POSTGRES_PASSWORD=psql_password
POSTGRES_HOST=local_ip
POSTGRES_PORT=port_for_db
```

* Создайте и примените миграции:
```
python manage.py makemigrations
python manage.py migrate

или

make migrate
```

* Воспользуйтесь командой для установки русского языка:
```
django-admin compilemessages

или

make compile-mes
```

* ЗАПУСК BACKEND-ЧАСТИ: Запустите сервер (воспользуйтесь командами или настройте запуск Django сервера в настройках.):

```
python manage.py runserver

или

make run
```

Другие команды в проекте можете посмотреть в Makefile.

Таким образом можно работать с backend-частью локально для отладки.

После запуска сервера. Вы сможете перейти на сайт с документацией http://127.0.0.1:8000/api/docs/ (если сервер запущен локально), и начать пользоваться всеми API методами проекта. 

Также вы можете схему данных .yaml файлом по адресу http://127.0.0.1:8000/api/schema/ (если сервер запущен локально).

### Либо с помощью Docker
* Измените файл **.env** в корневой папке проекта, заменив значение в строчке **"POSTGRES_HOST"** на Ваше название 
контейнера с базой данных:
```ini
#Project settings
DEBUG=True
USE_DEBUG_TOOLBAR=True

# Django settings
DJANGO_SECRET_KEY=django_secret_key

# PostgreSQL settings
POSTGRES_DB=db_name
POSTGRES_USER=psql_username
POSTGRES_PASSWORD=psql_password
POSTGRES_HOST=container_name(default:'db')
POSTGRES_PORT=port_for_db
```

* ЗАПУСК BACKEND-ЧАСТИ:: Воспользуйтесь командами:
```
docker compose build (для создания оптимального билда проекта).

docker compose up -d (для запуска docker compose контейнера (флаг -d запуск в фоновом режиме)).
```
- После старта будут выполнены миграции и компиляция сообщений:
  - makemigrations
  - migrate
  - compilemessages
  - collectstatic

Сервис будет доступен по вашему локальному адресу с портом 8000. Документация **(см. выше)**.

## Работа с API
<table>
    <tr>
        <th>API эндпоинт</th>
        <th>Метод</th>
        <th>Описание</th>
    </tr>
    <tr>
        <td>api/v1/departments/</td>
        <td>POST</td>
        <td>Создание нового подразделения</td>
    </tr>
    <tr>
        <td>api/v1/departments/{id}/employees/</td>
        <td>POST</td>
        <td>Создание сотрудника в подразделении</td>
    </tr>
    <tr>
        <td>api/v1/departments/{id}/</td>
        <td>GET</td>
        <td>Получение подразделений (детали + сотрудники + поддерево)</td>
        <td>
            Парамтеры запроса: 
            depth (по умолчанию 1, максимум 5) — глубина вложенных подразделений в ответе, 
            include_employees (по умолчанию true) - включать ли сотрудников подразделения в ответ
        </td>
    </tr>
    <tr>
        <td>api/v1/departments/{id}/</td>
        <td>PATCH</td>
        <td>Перемещение подразделение в другое (изменение родителя)</td>
    </tr>
    <tr>
        <td>api/v1/departments/{id}/</td>
        <td>DELETE</td>
        <td>Удаление подразделения</td>
        <td>
            Парамтеры запроса: 
            mode (cascade | reassign) — cascade — удалить подразделение, всех сотрудников и все дочерние подразделения | reassign — удалить подразделение, а сотрудников перевести в reassign_to_department_id, 
            reassign_to_department_id (обязателен, если mode=reassign) - id отдела в который будет выполнен перевод сотрудников
        </td>
    </tr>
</table>

## Автор
[Volkov Victor](https://github.com/VictorVolkov7/)