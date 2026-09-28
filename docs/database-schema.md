# Структура бази даних

Основна схема описана Django-моделями в `apps/*/models.py`. У production база
даних працює через `DATABASE_URL` (PostgreSQL), локально за замовчуванням
використовується `db.sqlite3`. Фактична схема створюється міграціями в
`apps/*/migrations/`.

## Основні таблиці та зв'язки

### Користувачі

- `users_customuser` — користувачі Django та профільні дані.
  - тема не зберігається в БД: авторизований користувач має її в session,
    гість — у `localStorage` браузера.
  - ім'я та прізвище не зберігаються; використовуються username, email,
    password, is_active, is_staff та інші службові поля Django.
- `auth_group`, `auth_permission`,
  `users_customuser_groups`, `users_customuser_user_permissions` —
  стандартні таблиці груп і дозволів Django.

### Матеріали

- `materials_category` — три тематичні категорії демо-даних: Спорт,
  Стиль життя, Новини.
- `materials_tag` — теги матеріалів.
- `materials_material` — новини та статті.
  - `author_id` -> `users_customuser.id` (`SET NULL`);
  - `category_id` -> `materials_category.id` (`SET NULL`);
  - `tags` — many-to-many через `materials_material_tags`.
- `materials_material_tags` — зв'язок матеріалів і тегів.

### Коментарі та модерація

- `comments_comment` — коментарі.
  - `user_id` -> `users_customuser.id` (`SET NULL`);
  - `material_id` -> `materials_material.id` (`PROTECT`);
  - `status`, `deleted_at` зберігають soft delete та модераційний стан.
- `moderation_moderationresult` — результат автоматичної модерації коментаря.
  - `comment_id` -> `comments_comment.id` (`PROTECT`).
- `moderation_moderationresultrule` — правила, які спрацювали для результату.
  - `moderation_result_id` -> `moderation_moderationresult.id`;
  - `moderation_rule_id` -> `moderation_moderationrule.id`.
- `moderation_moderationrule` — правила перевірки тексту.
  - `sanction_policy_id` -> `moderation_sanctionpolicy.id` (`PROTECT`).
- `moderation_violation` — порушення, пов'язане з коментарем.
  - `comment_id` -> `comments_comment.id` (`PROTECT`);
  - `user_id` -> `users_customuser.id` (`SET NULL`).
- `moderation_moderationaction` — дії модерації.
  - може посилатися на comment, violation, rule та попередню дію.
- `moderation_ban` — блокування користувача.
  - `user_id` -> `users_customuser.id`;
  - `violation_id` -> `moderation_violation.id`.
- `moderation_sanctionpolicy` — політики санкцій.
- `moderation_siterule` — правила сайту.

### Збережені матеріали та рекомендації

- `saved_savedmaterial` — збережені матеріали.
  - `user_id` -> `users_customuser.id`;
  - `material_id` -> `materials_material.id`;
  - унікальна пара user/material.
- `recommendations_viewhistory` — історія переглядів.
  - `user_id` -> `users_customuser.id`;
  - `material_id` -> `materials_material.id`.

### Імпорт

- `importers_externalsource` — RSS/Atom-джерела.
- `importers_importedmaterial` — імпортовані записи.
  - `external_source_id` -> `importers_externalsource.id` (`PROTECT`);
  - `material_id` -> `materials_material.id` (`SET NULL`, one-to-one).

### Налаштування

- `settings_app_sitesettings` — singleton глобальних налаштувань сайту.
  - `updated_by_id` -> `users_customuser.id` (`SET NULL`);
  - ключ singleton має значення `default`.

## Схема зв'язків

```text
CustomUser
  ├──< Material.author
  ├──< Comment.user
  ├──< SavedMaterial.user >── Material
  ├──< ViewHistory.user >── Material
  ├──< Violation.user
  ├──< Ban.user
  └──< SiteSettings.updated_by

Category ──< Material >──< Tag
Material ──< Comment ──< ModerationResult ──< ModerationResultRule >── ModerationRule
Comment ──< Violation ──< ModerationAction
SanctionPolicy ──< ModerationRule
ExternalSource ──< ImportedMaterial ──> Material
```

## Як перевірити фактичну схему

```powershell
python manage.py showmigrations
python manage.py sqlmigrate users 0002_customuser_theme
python manage.py dbshell
```

Для PostgreSQL у `dbshell` можна виконати:

```sql
\dt
\d users_customuser
\d materials_material
```
