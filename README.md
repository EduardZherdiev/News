# Портал новин міста

Django-застосунок із новинами, пошуком, акаунтами користувачів, коментарями, модерацією, збереженими матеріалами та рекомендаціями.

Production: [city-news-portal.onrender.com](https://city-news-portal.onrender.com/)

## Запуск локально

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements/local.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py create_portal_admin_group
python manage.py runserver
```

Перевірка стану: `http://127.0.0.1:8000/health/`.

Тести:

```powershell
pytest -q
```

Docker Compose запускає застосунок і PostgreSQL:

```powershell
docker compose up --build
```

Для production використовуються PostgreSQL, Gunicorn і WhiteNoise. Налаштування задаються через змінні середовища з `.env.example`.
