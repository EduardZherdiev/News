# Quickstart перевірки

## Передумови

- Python 3.12+, Docker, Docker Compose і PostgreSQL.
- Налаштовані змінні середовища та залежності проєкту.

## Підготовка

1. Запустити PostgreSQL через Docker Compose.
2. Застосувати міграції та створити групу `Portal Administrators`.
3. Створити гостя, звичайного користувача, заблокованого користувача й
   адміністратора.
4. Додати матеріали, активну `SiteRule`, тестові `ModerationRule` і
   конфігурації `SanctionPolicy`.

## Перевірки

1. Відкрити `Правила сайту` в ролях гостя, користувача й адміністратора.
2. Оновити єдиний активний текст правил в адміністративній частині та
   перевірити, що публічна сторінка відображає зміни.
3. Надіслати чистий коментар і перевірити `published`.
4. Надіслати заборонене слово, дублікат, rate limit і повторені символи;
   перевірити статус, `Violation` та санкцію.
5. Створити перше, повторне та багаторазове `high` порушення й перевірити
   тимчасові бани на 1 день, 1 тиждень і 1 місяць.
6. Створити `critical` правило в режимі постійного бану та окремо в режимі
   `manual_review`.
7. Повторити аналіз того самого коментаря й перевірити ідемпотентність.
8. Застосувати ручне рішення адміністратора, змінити або скасувати
   автоматичну санкцію та перевірити, що повторний аналіз її не перезаписує.
9. Перевірити вхід заблокованого користувача, заборону активних дій і
   автоматичне завершення тимчасового бану.
10. Перевірити статистику порушень, джерела рішень, типи та рейтинг
    користувачів.

Очікується відсутність витоку службових даних, дублювання санкцій і обходу
серверних permissions. Автоматизовані тести мають покривати ці сценарії та
контракти з `contracts/moderation-api.md`.

## Перевірка production на Render

Обов'язкові environment variables:

- `SECRET_KEY`;
- `DEBUG=False`;
- `DATABASE_URL`;
- `ALLOWED_HOSTS`;
- `CSRF_TRUSTED_ORIGINS`;
- `DJANGO_SETTINGS_MODULE`.

Перевірити послідовно:

1. Render створює PostgreSQL і web service з репозиторію GitHub.
2. Release command успішно застосовує міграції.
3. `collectstatic` завершується без помилок.
4. `/health/` повертає успішну відповідь.
5. Публічна сторінка, login, PostgreSQL read/write і static files працюють.
6. `DEBUG=False` не розкриває traceback, secrets або database credentials.
7. Повторний deploy не втрачає дані PostgreSQL.


## Фактичні команди реалізації

Локально (Python 3.12+):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements/local.txt
python manage.py migrate
python manage.py create_portal_admin_group
python manage.py check
pytest -q
```

Результат перевірки реалізації: `python manage.py check` без помилок, `makemigrations --check --dry-run` повідомляє `No changes detected`, а цільовий suite pytest проходить. Для production використовуйте `DJANGO_SETTINGS_MODULE=config.settings.production`, environment variables з `.env.example` і `render.yaml`.
