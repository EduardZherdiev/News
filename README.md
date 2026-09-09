# Портал новин міста

Django-проєкт із PostgreSQL/SQLite-compatible налаштуваннями, DRF, WhiteNoise, автоматичною модерацією коментарів, рекомендаціями та RSS/Atom імпортом.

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

## Основні URL

- `/` — опубліковані матеріали; `/search/?q=...` — пошук; `/site-rules/` — правила сайту.
- `/account/register/`, `/account/login/`, `/saved/`, `/recommendations/`.
- `/dashboard/` — адміністративна черга за permission.
- `/api/materials/`, `/api/search/`, `/api/saved-materials/`, `/api/recommendations/`.

## Render

`render.yaml` створює web service і PostgreSQL. Додайте `SECRET_KEY`, `ALLOWED_HOSTS` та `CSRF_TRUSTED_ORIGINS`; release command застосовує міграції, collectstatic виконується під час build. Media-файли не покладаються на ephemeral filesystem.
