# Переплёт — книжная лавка

Веб-приложение для публикации и поиска объявлений о продаже книг. Пользователь
регистрируется, добавляет книгу с ценой, городом, категорией и контактным
телефоном, а остальные посетители видят её в каталоге и могут написать продавцу
напрямую через Gmail.

## Технический стек

| Слой | Технология |
| --- | --- |
| Backend | Python 3.12, FastAPI, Uvicorn |
| БД | SQLite через SQLAlchemy 2.x (ORM) |
| Валидация | Pydantic v2 (`email-validator`) |
| Авторизация | Cookie-сессия (httponly), пароли — bcrypt через passlib |
| Frontend | Статический HTML/CSS/JS (ES modules, `fetch`) |

Зависимости зафиксированы в `requirements.txt`:

```text
fastapi==0.165.0
uvicorn==0.54.0
sqlalchemy==2.1.9
pydantic==2.14.4
email-validator==2.4.0
passlib==1.7.4
bcrypt==4.0.1
```

## Быстрый запуск

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# Linux/macOS:
source .venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload --port 8080
```

Откройте <http://localhost:8080>. Статический фронтенд раздаётся тем же
процессом FastAPI через `app.mount("/", StaticFiles(...))`, поэтому отдельный
Live Server или открытие HTML-файлов напрямую не требуется.

База `pereplet.db` создаётся автоматически при старте (`Base.metadata.create_all`).
Файл базы и `__pycache__` исключены из репозитория через `.gitignore`.

Интерактивная документация API доступна по адресам `/docs` и `/redoc`.

## Структура проекта

```text
pereplet-project/
├── main.py                 # Приложение FastAPI, маршруты и CORS
├── database.py             # Движок БД, сессии SQLAlchemy, модели User/Session/Listing
├── schemas.py              # Pydantic-схемы запросов и ответов
├── requirements.txt        # Зависимости
├── pereplet.db             # Локальная БД (создаётся автоматически, не в git)
└── frontend/
    ├── index.html          # Каталог книг с фильтрами и поиском
    ├── add.html            # Форма добавления книги
    ├── edit.html           # Форма редактирования книги (?id=)
    ├── my.html             # Книги текущего пользователя
    ├── login.html          # Вход
    ├── register.html       # Регистрация
    ├── js/
    │   ├── api.js          # Обёртка над fetch, получение текущего пользователя
    │   ├── index.js        # Каталог, фильтры, удаление и смена статуса
    │   ├── add.js          # Отправка новой книги
    │   ├── edit.js         # Загрузка и сохранение книги
    │   ├── my.js           # Список своих книг
    │   ├── login.js        # Вход
    │   └── register.js     # Регистрация
    └── styles/style.css    # Общие стили
```

## Модель данных

**User** — `id`, `name`, `email` (уникальный), `password_hash`, `role`
(`user` по умолчанию, `admin` для расширенных прав), `created_at`.

**Session** — `id` (hex UUID), `user_id` (FK → users), `expires_at`
(24 часа от момента входа).

**Listing** — `id`, `title`, `description`, `price`, `category`, `city`,
`image_url`, `is_sold`, `owner_id` (FK → users), `created_at`, а также
вычисляемые свойства `owner_name` и `owner_email`.

Категории (`schemas.Category`): `fiction`, `nonfiction`, `textbooks`,
`comics`, `rare`, `other`.

## API

Все ответы — JSON. Авторизованные методы ожидают cookie `session_id`.

| Метод | Путь | Назначение |
| --- | --- | --- |
| POST | `/auth/register` | Регистрация, `201`, возвращает `UserOut` |
| POST | `/auth/login` | Вход, выставляет cookie сессии, возвращает `UserOut` |
| POST | `/auth/logout` | Удаляет сессию и cookie |
| GET | `/auth/me` | Текущий пользователь, `401` если не авторизован |
| GET | `/listings/` | Каталог, фильтры `category`, `city`, `q` (по названию) |
| GET | `/listings/my` | Объявления текущего пользователя |
| GET | `/listings/{id}` | Одна книга |
| POST | `/listings/` | Создание объявления, `201` |
| PUT | `/listings/{id}` | Обновление объявления (владелец или администратор) |
| PATCH | `/listings/{id}/sold` | Переключение флага `is_sold` |
| DELETE | `/listings/{id}` | Удаление объявления, `204` |

### Схемы

- `UserCreate`: `name` (не пустой), `email`, `password` (минимум 6 символов).
- `ListingCreate` / `ListingBase`: `title`, `description?`, `price >= 0`,
  `category`, `city`, `image_url?`, `phone?` (телефон продавца).
- `ListingUpdate`: те же поля плюс `is_sold`; все поля необязательны.
- `ListingOut`: все поля объявления, `owner_id`, `owner_name`, `owner_email`,
  `is_sold`, `created_at`.

Пароли хешируются bcrypt и никогда не возвращаются в API. Права на изменение и
удаление проверяются на сервере: скрытие кнопок в интерфейсе — только удобство,
не защита.

## Фронтенд

Клиент использует ES-модули и функцию `api(path, options)` из `js/api.js` с
`credentials: "include"`, чтобы браузер отправляет cookie сессии.

- Каталог и «Мои книги» отображают имя, телефон и почту продавца.
- Ссылка на почту открывает Gmail с готовым письмом (`view=cm&to=...`) в новой
  вкладке.
- Кнопки редактирования/удаления показываются владельцу и администратору.
- Ошибки API выводятся через `alert`: `400` — некорректные данные, `401` — нет
  авторизации, `403` — нет прав, `404` — книга не найдена.

## Ограничения и возможные улучшения

- Хранилище — локальный SQLite; для продакшена нужно вынести БД и секреты в
  окружение и настроить миграции (Alembic).
- CORS явно разрешает только `http://localhost:8080` и `http://127.0.0.1:8080`.
- Поиск фильтрует только по названию книги.
- Администратор назначается вручную в базе (поле `role`).
