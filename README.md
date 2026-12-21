# LMS API (Django REST Framework)

Бэкенд для LMS-системы (онлайн-обучения) на Django + DRF.

## Функционал
- Кастомная модель User (AbstractBaseUser, вход по email).
- Модели Course и Lesson, связь один-ко-многим.
- CRUD для курсов (ViewSet) и уроков (Generic).
- JWT-авторизация и регистрация.
- Права доступа: модераторы, владельцы объектов.
- Платежи через Stripe (создание продукта, цены, сессии).
- Подписки на обновления курсов.
- Пагинация, фильтрация платежей.
- Celery + Redis: фоновые задачи (рассылка писем, блокировка неактивных пользователей).
- Документация Swagger/ReDoc.

## Стек технологий
- Python 3.11
- Django 5.2, Django REST Framework
- PostgreSQL
- Redis, Celery, Celery Beat
- JWT (djangorestframework-simplejwt)
- drf-spectacular (Swagger)
- Stripe API
- Docker, Docker Compose

## Структура проекта
- `config/` — настройки, маршруты, Celery.
- `users/` — пользователи, платежи, подписки, задачи.
- `lms/` — курсы, уроки, задачи.

## Запуск через Docker Compose

1. Скопируйте `.env.template` в `.env` и заполните переменные:
   - `SECRET_KEY` — секретный ключ Django
   - `DB_NAME`, `DB_USER`, `DB_PASSWORD` — данные PostgreSQL
   - `STRIPE_SECRET_KEY` — тестовый ключ Stripe
   - `REDIS_URL` — для Docker: `redis://redis:6379/0`
   - `DB_HOST` — для Docker: `db`

2. Соберите и запустите все сервисы одной командой:
   ```bash
   docker compose up --build
   ```
   
3. Создайте суперпользователя:

```bash
docker compose exec web python manage.py createsuperuser
```

4. Приложение доступно:
   - [API](http://127.0.0.1:8000/api/)
   - [Swagger UI](http://127.0.0.1:8000/api/docs/swagger/)
   - [ReDoc](http://127.0.0.1:8000/api/docs/redoc/)
   - [Админка](http://127.0.0.1:8000/admin/)
   
## Остановить и удалить контейнеры:

```bash
docker compose down
```

## Полезные команды:

```bash 
docker compose logs -f web
docker compose ps
docker compose exec web python manage.py migrate
```

# Локальный запуск (без Docker)
## Создайте виртуальное окружение и установите зависимости:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Настройте .env (DB_HOST=127.0.0.1, REDIS_URL=redis://127.0.0.1:6379/0).

### Запустите PostgreSQL и Redis локально.

### Выполните миграции и создайте суперпользователя:

```powershell
python manage.py migrate
python manage.py createsuperuser
```

### Запустите Celery Worker, Beat и сервер (в отдельных терминалах):

```powershell
celery -A config worker -l info -P solo
celery -A config beat -l info
python manage.py runserver
```

## Тестирование

```bash
docker compose exec web python manage.py test
```

### или локально:

```powershell
python manage.py test
```

## CI/CD и GitHub Actions

В проекте настроен пайплайн `.github/workflows/ci-cd.yml`:

1. **lint** — проверка кода `flake8` (миграции и `config/settings.py` исключены через `.flake8`).
2. **test** — запуск тестов Django (в CI используется SQLite через ветку `if 'test' in sys.argv` в `settings.py`).
3. **build** — сборка Docker-образа и публикация в Docker Hub (`elixlall/lms_project:latest`).
4. **deploy** — деплой на удалённый сервер по SSH:
   - переключение на ветку `main` и `git pull`,
   - `docker compose pull`,
   - `docker compose run --rm migrate`,
   - `docker compose up -d --remove-orphans`.

### GitHub Secrets

В настройках репозитория (**Settings → Secrets and variables → Actions**) должны быть заданы:

| Secret | Значение |
|---|---|
| `DOCKER_HUB_USERNAME` | `elixlall` |
| `DOCKER_HUB_ACCESS_TOKEN` | Personal Access Token Docker Hub (Read & Write) |
| `SSH_KEY` | приватный SSH-ключ (содержимое `~/.ssh/id_ed25519`) |
| `SSH_USER` | `deploy` |
| `SERVER_IP` | `85.192.30.41` |
| `DEPLOY_DIR` | `/opt/lms_project` |
| `SECRET_KEY` | секретный ключ Django |
| `DB_NAME` | `lms_db` |
| `DB_USER` | `lms_user` |
| `DB_PASSWORD` | `lms_password` |
| `STRIPE_SECRET_KEY` | тестовый ключ Stripe |
| `ALLOWED_HOSTS` | `85.192.30.41` |

### Доступ к развёрнутому приложению

После успешного деплоя приложение доступно на сервере:

- Swagger UI: http://85.192.30.41/api/docs/swagger/
- Админка: http://85.192.30.41/admin/

## Лицензия
MIT