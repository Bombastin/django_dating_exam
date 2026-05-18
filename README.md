# Dating API

Django REST Framework API для платформы знакомств и общения пользователей.

## Описание

Проект реализует API для веб-платформы знакомств.

В приложении доступны:

- регистрация и авторизация пользователей через email;
- JWT-авторизация;
- профиль пользователя;
- фотогалерея профиля;
- выбор главной фотографии;
- просмотр списка профилей;
- получение случайного профиля с предварительной фильтрацией;
- лайк и дизлайк профилей;
- история просмотренных профилей;
- список понравившихся пользователей;
- список непонравившихся пользователей;
- история лайков профиля пользователя;
- приглашения на свидание / обмен контактами при взаимном лайке;
- автоматический подсчёт количества лайков;
- удаление файлов изображений с диска при удалении записи;
- Swagger-документация;
- CORS для открытого API;
- запуск через Docker Compose.

## Технологии

- Python
- Django
- Django REST Framework
- PostgreSQL
- Django ORM
- Simple JWT
- drf-spectacular
- django-cors-headers
- django-filter
- Pillow
- Docker
- Docker Compose
- Black
- Isort

## Основные сущности

### User

Кастомная модель пользователя с авторизацией по email.

Содержит:

- email;
- ФИО;
- пол;
- возраст;
- город;
- увлечения;
- статус;
- настройки приватности;
- количество лайков.

### ProfilePhoto

Модель фотографии профиля.

Содержит:

- пользователя;
- изображение;
- признак главной фотографии;
- дату загрузки.

У одного пользователя может быть несколько фотографий. Одна из фотографий может быть выбрана главной.

### Interaction

Модель взаимодействия пользователя с профилем.

Поддерживает:

- лайк;
- дизлайк.

Один пользователь может иметь только одно актуальное взаимодействие с другим пользователем.

### ProfileView

Модель истории просмотренных профилей.

Содержит:

- пользователя, который посмотрел профиль;
- пользователя, чей профиль был просмотрен;
- дату и время просмотра.

### ContactRequest

Модель приглашения на свидание или обмена контактами.

Приглашение можно создать только при взаимном лайке пользователей.

## API endpoints

```text
POST    /api/register/                 регистрация пользователя

POST    /api/auth/token/                получение JWT-токена
POST    /api/auth/token/refresh/        обновление JWT-токена

GET     /api/users/me/                  профиль текущего пользователя
PUT     /api/users/me/                  обновление профиля текущего пользователя
PATCH   /api/users/me/                  частичное обновление профиля текущего пользователя

GET     /api/profiles/                  список профилей
GET     /api/profiles/{id}/             подробная информация о профиле
GET     /api/profiles/random/           случайный профиль

GET     /api/photos/                    список фотографий
POST    /api/photos/                    загрузка фотографии
GET     /api/photos/{id}/               информация о фотографии
PUT     /api/photos/{id}/               обновление фотографии
PATCH   /api/photos/{id}/               частичное обновление фотографии
DELETE  /api/photos/{id}/               удаление фотографии

GET     /api/interactions/              список взаимодействий
POST    /api/interactions/              лайк или дизлайк
GET     /api/interactions/{id}/         информация о взаимодействии
PUT     /api/interactions/{id}/         обновление взаимодействия
PATCH   /api/interactions/{id}/         частичное обновление взаимодействия
DELETE  /api/interactions/{id}/         удаление взаимодействия

GET     /api/views-history/             история просмотренных профилей
POST    /api/views-history/             добавление просмотра

GET     /api/liked-profiles/            понравившиеся пользователи
GET     /api/disliked-profiles/         непонравившиеся пользователи
GET     /api/likes-history/             история лайков профиля

GET     /api/contact-requests/          список приглашений
POST    /api/contact-requests/          создание приглашения
GET     /api/contact-requests/{id}/     информация о приглашении
PUT     /api/contact-requests/{id}/     обновление приглашения
PATCH   /api/contact-requests/{id}/     частичное обновление приглашения
DELETE  /api/contact-requests/{id}/     удаление приглашения

GET     /api/schema/                    OpenAPI schema
GET     /api/docs/                      Swagger UI
```

## Фильтрация профилей

Список профилей поддерживает фильтрацию и поиск.

Примеры:

```text
/api/profiles/?gender=female
/api/profiles/?city=Almaty
/api/profiles/?relationship_status=searching
/api/profiles/?min_age=20
/api/profiles/?max_age=35
/api/profiles/?search=спорт
/api/profiles/?ordering=age
/api/profiles/?ordering=-likes_count
```

Получение случайного профиля также учитывает параметры фильтрации:

```text
/api/profiles/random/?gender=female&city=Almaty&min_age=20&max_age=35
```

## Swagger

Swagger-документация доступна по адресу:

```text
http://127.0.0.1:8000/api/docs/
```

OpenAPI-схема доступна по адресу:

```text
http://127.0.0.1:8000/api/schema/
```

## Авторизация

В проекте используется JWT-авторизация.

Получить токен можно через endpoint:

```text
POST /api/auth/token/
```

Пример тела запроса:

```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

Для авторизованных запросов нужно передавать access token в заголовке:

```text
Authorization: Bearer <access_token>
```

## Запуск через Docker Compose

1. Собрать и запустить проект:

```bash
docker compose up --build
```

2. Открыть Swagger:

```text
http://127.0.0.1:8000/api/docs/
```

3. Открыть административную панель:

```text
http://127.0.0.1:8000/admin/
```

4. Остановить контейнеры:

```bash
docker compose down
```

## Создание суперпользователя

Если нужно создать администратора внутри Docker-контейнера:

```bash
docker compose exec web python manage.py createsuperuser
```

В проекте используется кастомная модель пользователя, поэтому вход выполняется по email.

## Локальный запуск без Docker

1. Создать виртуальное окружение:

```bash
py -m venv .venv
```

2. Активировать виртуальное окружение:

```powershell
.\.venv\Scripts\Activate.ps1
```

3. Установить зависимости:

```bash
pip install -r requirements.txt
```

4. Настроить PostgreSQL и переменные окружения в `.env`.

Пример `.env`:

```env
SECRET_KEY=django-insecure-exam-local-secret-key
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost,0.0.0.0

POSTGRES_DB=dating_exam_db
POSTGRES_USER=dating_exam_user
POSTGRES_PASSWORD=dating_exam_password
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
```

5. Применить миграции:

```bash
python manage.py migrate
```

6. Создать суперпользователя:

```bash
python manage.py createsuperuser
```

7. Запустить сервер:

```bash
python manage.py runserver
```

8. Открыть Swagger:

```text
http://127.0.0.1:8000/api/docs/
```

## Тесты

Запуск тестов локально:

```bash
python manage.py test
```

Запуск тестов через Docker:

```bash
docker compose exec web python manage.py test
```

## Проверка проекта

```bash
python manage.py check
```

Через Docker:

```bash
docker compose exec web python manage.py check
```

## Форматирование кода

```bash
isort .
black .
```

Через Docker:

```bash
docker compose exec web isort .
docker compose exec web black .
```

## Оптимизация запросов

В проекте используются:

- `select_related`;
- `prefetch_related`;
- индексы в моделях;
- фильтрация queryset;
- пагинация;
- ограничение выдачи профилей с учётом приватности и статуса пользователя.

## Валидация

В проекте реализованы проверки:

- возраст пользователя должен быть от 18 до 100 лет;
- обязательные текстовые поля не должны быть пустыми;
- нельзя лайкать или дизлайкать самого себя;
- нельзя добавлять свой профиль в историю просмотров;
- нельзя отправлять приглашение самому себе;
- приглашение доступно только при взаимном лайке;
- у пользователя может быть только одна главная фотография профиля.

## Приватность

Профили со статусом приватности `hidden` не отображаются в общем списке профилей.

Администраторы и суперпользователи не отображаются в списке потенциальных профилей для знакомства.