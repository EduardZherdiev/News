# Контракт moderation API

## Публічні endpoint-и

- `GET /site-rules/` — активна опублікована версія правил; доступна всім.
- `GET /materials/{material_id}/comments/` — лише `published` коментарі,
  крім власного непублічного коментаря авторизованого користувача.

## Основні REST-контракти порталу

- `GET /api/materials/` — доступні матеріали з allowlist sorting і pagination.
- `GET /api/materials/{material_id}/` — деталі доступного матеріалу.
- `GET /api/categories/{slug}/materials/` — матеріали категорії.
- `GET /api/tags/{slug}/materials/` — матеріали тегу.
- `GET /api/search/?q={query}` — пошук у назві, анонсі та тексті.
- `GET /api/recommendations/` — персоналізована стрічка для authenticated
  user.
- `GET /api/saved-materials/` — список збережених матеріалів.
- `POST /api/saved-materials/` і `DELETE /api/saved-materials/{id}/` —
  ідемпотентне керування збереженнями.

Усі відповіді списків мають стабільну pagination shape, а невідомі параметри
сортування не потрапляють безпосередньо до ORM.

## Користувацькі endpoint-и

- `POST /materials/{material_id}/comments/` — приймає `body`, повертає
  `comment_id`, `status`, `message` і `moderation_state`.
- `GET /account/comments/{comment_id}/moderation-status/` — статус і
  зрозуміле пояснення власного коментаря без розкриття службових патернів.

## Адміністративні endpoint-и

- `GET /admin/moderation/comments/`
- `POST /admin/moderation/comments/{comment_id}/actions/`
- `GET /admin/moderation/violations/`
- `POST /admin/moderation/violations/{violation_id}/review/`
- `GET|POST /admin/moderation/rules/`
- `PATCH|DELETE /admin/moderation/rules/{rule_id}/`
- `GET /admin/moderation/statistics/`
- `GET|POST /admin/site-rules/`
- `PUT /admin/site-rules/` — оновлює єдиний активний текст правил.

Усі адміністративні endpoint-и потребують відповідних Django permissions.

## Форма рішення

```json
{
  "decision": "published|pending|hidden|rejected",
  "severity": "low|medium|high|critical|null",
  "matched_rules": ["rule-id"],
  "source": "automatic|administrator",
  "action": "warning|hide_comment|reject_comment|temporary_ban|permanent_ban|null",
  "message": "Людинозрозуміле повідомлення українською мовою"
}
```

Однаковий `idempotency_key` не створює повторної санкції чи дубліката
порушення.

## Політика санкцій

- `low`: `warning`.
- `medium`: `hide_comment` або `reject_comment` і `warning`.
- `high`: `temporary_ban` із тривалістю за історією порушень.
- `critical`: `permanent_ban` або `manual_review` за конфігурацією правила.

Адміністративні дії `change_sanction`, `cancel_sanction` і `unban` можуть
скасувати або змінити автоматичне рішення. Політика санкцій містить пороги,
часове вікно, тривалість і режим рішення та не зашивається в коді.

## Помилки та доступ

- `401` — відсутня автентифікація для захищеного ресурсу.
- `403` — автентифікований користувач не має потрібного permission або має
  активний ban для забороненої дії.
- `404` — ресурс не існує або недоступний поточному користувачу.
- `400` — невалідні вхідні дані або заборонений параметр.
- `409` — конфлікт ідемпотентності або паралельна адміністративна зміна.

Повідомлення для користувача українською; внутрішні stack traces і патерни
модерації не повертаються.
