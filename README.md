# Портал новин міста

Django-проєкт із PostgreSQL/SQLite-compatible налаштуваннями, DRF, WhiteNoise, автоматичною модерацією коментарів, рекомендаціями та RSS/Atom імпортом.

Документація: [архітектура](docs/project-architecture.md), [алгоритм рекомендацій](docs/recommendation-algorithm.md), [адміністративна панель](docs/admin-panel.md).

## Локальний запуск

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements/local.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py create_portal_admin_group
python manage.py runserver
```

Health check: `http://127.0.0.1:8000/health/`. Тести: `pytest -q`. Docker Compose запускає web і PostgreSQL: `docker compose up --build`.

### Тестові облікові записи

Команда `seed_demo_data` створює їх лише для локальної розробки:

| Роль | Логін | Пароль |
|---|---|---|
| Адміністратор | `admin` | `AdminNews2026!` |
| Редактор | `editor` | `EditorNews2026!` |
| Читач | `reader` | `ReaderNews2026!` |

Адміністратор: `http://localhost:8000/admin/`. Не використовуйте ці паролі у production.

## Основні URL

- `/` — опубліковані матеріали; `/search/?q=...` — пошук; `/site-rules/` — правила сайту.
- `/account/register/`, `/account/login/`, `/saved/`, `/recommendations/`.
- `/dashboard/` — адміністративна черга за permission.
- `/api/materials/`, `/api/search/`, `/api/saved-materials/`, `/api/recommendations/`.

## Render

`render.yaml` створює web service і PostgreSQL. Додайте `SECRET_KEY`, `ALLOWED_HOSTS` та `CSRF_TRUSTED_ORIGINS`; release command застосовує міграції, collectstatic виконується під час build. Media-файли не покладаються на ephemeral filesystem.
