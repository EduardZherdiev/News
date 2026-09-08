# Implementation Plan: Портал новин міста

**Branch**: `001-city-news-portal` | **Date**: 2026-09-08 | **Spec**:
[spec.md](spec.md)

**Input**: Поточна специфікація порталу та підтверджені Clarifications,
включно з конфігурованою автоматичною модерацією і deployment на Render.

## Summary

Проєкт реалізується як один Django web application із модульними Django
applications та PostgreSQL із початку розробки. Серверний інтерфейс працює
через Django Templates, HTML, CSS і JavaScript; Django REST Framework
використовується для стабільних контрактів, де це виправдано.

Бізнес-логіка ізолюється у сервісах: `RecommendationService`,
`ModerationService`, `SanctionPolicyService`, `ImportService` і
`StatisticsService`. Новини та статті використовують універсальну модель
`Material`, а автоматична модерація є окремим application `moderation`.

MVP застосовує пояснювані правила без Machine Learning:

- `low` — попередження та запис порушення;
- `medium` — приховування або відхилення коментаря та попередження;
- `high` — тимчасовий бан, ескальований за історією порушень;
- `critical` — постійний бан або `manual_review` за конфігурацією.

Production deployment виконується на Render з `DEBUG=False`, PostgreSQL,
environment variables, `DATABASE_URL`, `SECRET_KEY`, `ALLOWED_HOSTS` і
WhiteNoise для static files.

## Technical Context

**Language/Version**: Python 3.12+

**Primary Dependencies**: Django, Django REST Framework, PostgreSQL driver,
WhiteNoise; RSS/Atom parser додається лише після підтвердження необхідності
та вибору сумісної бібліотеки

**Storage**: PostgreSQL через Django ORM; media files зберігаються окремо від
PostgreSQL відповідно до можливостей Render, а в базі зберігаються метадані та
посилання

**Testing**: Django test runner або наявний pytest-compatible runner; unit,
integration, permission, contract і smoke tests

**Target Platform**: локальний Docker Compose та production Linux web service
на Render

**Project Type**: монолітний серверний web application із модульними Django
applications, Django Admin і розширюваним REST API

**Performance Goals**: 95% основних сторінок відповідають не довше 2 секунд;
95% автоматичних модерацій одного коментаря завершуються не довше 500 мс;
публічний пошук і списки підтримують цільове навантаження MVP без
необґрунтованого кешування

**Constraints**: PostgreSQL з першого дня; Django ORM; raw SQL лише за
документованої крайньої необхідності; без Machine Learning у MVP; views не
містять основної бізнес-логіки; секрети лише через environment variables;
production `DEBUG=False`

**Scale/Scope**: один міський портал, одна редакційна організація, три
основні ролі, до 100 000 матеріалів і 1 000 000 коментарів у перспективному
масштабі; MVP включає web UI, Django Admin, власний Dashboard для workflow,
базові REST-контракти та Render deployment

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- **Модульність**: PASS — кожна предметна область має окремий application.
- **Якість коду**: PASS — Python 3.12+, PEP 8, Django best practices,
  англійські технічні ідентифікатори.
- **Дані**: PASS — PostgreSQL і Django ORM є єдиним основним шляхом до даних.
- **Безпека**: PASS — Django Authentication, Groups, Permissions, CSRF,
  валідація, захист активних дій заблокованих користувачів і secrets через
  environment variables.
- **Сервісний шар**: PASS — рекомендації, модерація, санкції, імпорт і
  статистика не реалізуються в views.
- **Тестування**: PASS — критичні сценарії мають unit та integration tests.
- **Документація**: PASS — пояснення українською, програмні ідентифікатори
  англійською.
- **Розширюваність**: PASS — REST contracts, adapter boundary для імпортерів
  та майбутніх moderation providers.
- **Deployment**: PASS — production settings, Render, PostgreSQL,
  WhiteNoise і health check описані нижче.
- **Порушення**: відсутні.

## Загальна архітектура

Потік запиту має такі шари:

1. URL routing приймає HTTP-запит.
2. View або DRF endpoint перевіряє автентифікацію, permissions і форму вхідних
   даних.
3. Service layer виконує бізнес-операцію в транзакції, якщо змінюються
   пов'язані сутності.
4. Django ORM працює з PostgreSQL.
5. Template або serializer формує відповідь.

Спільні правила доступу, активний бан, повідомлення про помилки та аудит
використовують повторно через `core` і `users`, а не копіюються у views.

### Django applications

| Application | Відповідальність |
|---|---|
| `core` | базові mixins, error handling, health check, спільні утиліти, base templates |
| `users` | `CustomUser` на основі `AbstractUser`, registration, ban checks, groups і permissions |
| `materials` | `Material`, `Category`, `Tag`, публічні списки, пошук, сортування |
| `comments` | `Comment`, форми, публічне відображення та інтеграція з moderation |
| `saved` | `SavedMaterial`, додавання, видалення та список збережених |
| `recommendations` | `ViewHistory`, профіль інтересів і `RecommendationService` |
| `moderation` | `SiteRule`, rules, results, violations, sanctions, moderation statistics |
| `dashboard` | власні редакційні та модераційні workflow, агрегована статистика |
| `settings_app` | єдиний `SiteSettings` і глобальне оформлення |
| `importers` | RSS/Atom sources, preview, deduplication і import services |

`django.contrib.admin` використовується як базовий CRUD та технічний back
office. Власний `dashboard` потрібен для редакційних черг, moderation queue,
рейтингової статистики, застосування санкцій і зручних масових операцій.

## Структура Django-проєкту

```text
News/
├── manage.py
├── config/
│   ├── settings/
│   │   ├── base.py
│   │   ├── local.py
│   │   └── production.py
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── apps/
│   ├── core/
│   ├── users/
│   ├── materials/
│   ├── comments/
│   ├── saved/
│   ├── recommendations/
│   ├── moderation/
│   ├── dashboard/
│   ├── settings_app/
│   └── importers/
├── templates/
├── static/
├── media/
├── tests/
│   ├── integration/
│   ├── contract/
│   └── smoke/
├── Dockerfile
├── docker-compose.yml
├── requirements/
│   ├── base.txt
│   ├── local.txt
│   └── production.txt
├── render.yaml
└── README.md
```

## Authentication і authorization

- Використовується Django Authentication System із session-based login для
  web UI.
- Registration створює користувача через форму з серверною валідацією.
- Паролі ніколи не зберігаються або не логуються у відкритому вигляді.
- `CustomUser` використовується з початку проєкту; окрема модель `Profile` у v1
  не створюється, оскільки специфікація не вимагає додаткових полів.
- `LoginRequiredMixin`, permission decorators і DRF permission classes
  захищають відповідні endpoint-и.
- Активний `Ban` перевіряється централізовано для коментарів, збережень,
  особистої стрічки та інших активних дій.
- Заблокований користувач може увійти, побачити повідомлення про блокування,
  правила сайту та вийти.

### Groups і Permissions

Створюється група `Portal Administrators` із мінімально необхідними
permissions. Окремі permissions призначаються для:

- керування матеріалами;
- публікації та архівування;
- керування категоріями й тегами;
- модерування коментарів;
- керування `ModerationRule`;
- редагування `SiteRule`;
- керування користувачами та банами;
- перегляду статистики;
- керування `SiteSettings`;
- запуску імпорту.

Власний Dashboard перевіряє ці permissions на сервері. Приховування кнопки в
шаблоні не вважається контролем доступу.

## Автоматична модерація і санкції

`moderation` надає `ModerationService`, який:

1. приймає `Comment` і контекст користувача;
2. нормалізує текст;
3. запускає активні evaluators за `rule_type`;
4. збирає всі спрацьовані правила та найвищу severity;
5. створює `ModerationResult` і `Violation`;
6. обирає `SanctionPolicy` з урахуванням історії;
7. ідемпотентно створює `ModerationAction` і, за потреби, `Ban`;
8. повертає пояснюване рішення для view або serializer.

Правила:

- `low`: warning;
- `medium`: hide або reject + warning;
- `high`: temporary ban; базово 1 день, 1 тиждень, 1 місяць для першого,
  повторного та багаторазового порушення;
- `critical`: permanent ban або `manual_review` за конфігурацією.

`SanctionPolicy` зберігає severity, threshold, time window, action type,
duration і decision mode. Значення не дублюються в коді. Адміністратор може
змінити або скасувати автоматичну санкцію; `supersedes_action` зберігає
ланцюг рішень, а `moderation_locked` захищає ручне рішення від повторного
автоматичного аналізу.

Для майбутнього AI використовується provider interface, але жоден зовнішній
moderation service не є залежністю MVP.

## Recommendation architecture

`recommendations` зберігає `ViewHistory` і не переносить рекомендаційну
логіку в `Material` або templates.

`RecommendationService`:

- будує ваги інтересів за тегами та категоріями;
- враховує частоту переглядів;
- додає popularity score;
- додає freshness score;
- виключає недоступні, archived і вже недоречні матеріали;
- повертає детермінований рейтинг із fallback на нові та популярні матеріали.

Розрахунок може виконуватися під час запиту для MVP. Окреме кешування або
фонова агрегація додаються лише після вимірювання продуктивності.

## Search і sorting

- MVP використовує Django ORM з `Q`-умовами для `title`, `excerpt` і `body`.
- Матеріали використовують унікальний `slug` для людиночитабельних URL;
  конфлікти slug розв'язуються числовим суфіксом на кшталт `-2`, `-3`.
- Query string нормалізується та обмежується за довжиною.
- Майбутній PostgreSQL Full Text Search із `SearchVector` ізолюється за
  repository/service boundary.
- Сортування приймає лише allowlist параметрів: `published_at`, `author`,
  `tag`; невідоме значення замінюється на `-published_at`.
- Усі списки фільтрують матеріали за статусом і правом доступу до вибірки.

## RSS/Atom import

`importers` використовує `ExternalSource`, adapter interface і
`ImportService`. Для першої версії підтримуються RSS та Atom.

Потік:

1. Адміністратор створює source URL.
2. Adapter отримує feed із timeout і контрольованим розміром відповіді.
3. Dashboard показує preview без автоматичної публікації.
4. Адміністратор обирає записи для імпорту.
5. Transactional import створює draft `Material` і provenance metadata.
6. Unique external identifier або canonical URL запобігає дублюванню.
7. Публікація відбувається окремою дозволеною дією після перевірки прав.

Повний текст не копіюється, якщо це суперечить авторським правам або умовам
джерела; зберігаються attribution і source URL.

## Dashboard, Django Admin і статистика

### Django Admin

Django Admin покриває технічний CRUD для моделей, швидке редагування
категорій, тегів, правил, користувачів і первинного перегляду даних.

### Власний Dashboard

Dashboard покриває:

- moderation queue і пояснення рішень;
- масові дії над коментарями;
- санкції, бани, unban і зміну тривалості;
- редакційний workflow draft/publish/archive;
- preview та підтвердження імпорту;
- рейтинги статистики;
- глобальні SiteSettings.

### Статистика

`StatisticsService` будує рейтинги за переглядами, коментарями та
збереженнями, а також moderation metrics: загальні порушення, automatic/manual
source, типи порушень і користувачі з найбільшою кількістю порушень.
Фільтрація за періодом, сортування та limit використовують allowlist і
параметризовані ORM-запити.

## SiteSettings і frontend

`SiteSettings` має один активний глобальний запис із валідованими:

- background color;
- primary text color;
- base font size.

`SiteSettings` має singleton key на рівні бази даних, а `updated_by` є
nullable ForeignKey до `CustomUser` із `SET_NULL`. `Material.author`,
`Comment.user` і `Material.category` також nullable та використовують
`SET_NULL`; історичні `Ban`, `Violation` і `ModerationAction` не видаляються
разом із користувачем.

Шаблони отримують налаштування через context processor або явно підготовлений
контекст. Значення санітизуються, а CSS variables генеруються без виконання
довільного CSS. Responsive layout перевіряється для 360–1920 CSS-пікселів.

## Тестування

- **Unit**: validators, normalizer, rule evaluators, scoring,
  `SanctionPolicyService`, permission predicates.
- **Integration**: registration, login, banned-user restrictions, comment
  lifecycle, material access, saved materials, import transaction.
- **Contract**: moderation endpoints, response statuses, idempotency,
  permission failures.
- **Smoke**: home, lists, material detail, rules page, login, dashboard,
  health check.
- **Security**: CSRF, access control, password handling, hostile input,
  no raw SQL injection path, no secret leakage.
- **Deployment**: production settings, static files, database connection,
  Render start command і migration command.

## Git/GitHub strategy

- `main` містить стабільний production-ready стан.
- Кожна функція розробляється у feature branch від `main`.
- Pull request MUST містити опис, тестове підтвердження та вплив на міграції.
- Commit-и мають бути малими й тематичними; секрети та `.env` не комітяться.
- GitHub Actions можуть виконувати тести та перевірку конфігурації без
  дублювання production deployment логіки.
- Міграції, документація та зміни API переглядаються разом із кодом.

## Render deployment

`render.yaml` описує web service та PostgreSQL database або посилається на
керовану базу Render. Production configuration MUST:

- встановлювати `DEBUG=False`;
- читати `SECRET_KEY` з environment variables;
- читати `DATABASE_URL` з environment variables;
- задавати `ALLOWED_HOSTS` і trusted origins;
- запускати `collectstatic`;
- запускати міграції перед або під час deploy за безпечним release command;
- використовувати WhiteNoise для static files;
- мати `/health/` endpoint без автентифікації;
- не виводити secrets у logs.

Робочий порядок: створити Render PostgreSQL, додати environment variables,
застосувати migrations, виконати `collectstatic`, перевірити health check,
login, database read/write і static files. Media storage не повинен покладатися
на ephemeral filesystem Render.

## Покроковий порядок реалізації

1. Створити Django project, settings split, Docker Compose і PostgreSQL.
2. Додати base dependencies, environment configuration і health check.
3. Створити `core`, `users`, custom permissions і `Portal Administrators`.
4. Реалізувати `materials`, `Category`, `Tag`, `Material` і публічні шаблони.
5. Додати `CustomUser`, authentication, access rules і бан-перевірки.
6. Реалізувати `comments` та інтеграцію з `ModerationService`.
7. Реалізувати `moderation`, rules, violations, policies, actions і bans.
8. Додати `saved` та `recommendations` із view history.
9. Додати search, sorting і material/category/tag pages.
10. Реалізувати `dashboard`, Django Admin customization і statistics.
11. Реалізувати `settings_app` та responsive frontend.
12. Реалізувати RSS/Atom adapters, preview, import і deduplication.
13. Додати DRF contracts для стабільних зовнішніх і внутрішніх інтеграцій.
14. Додати повний набір unit, integration, contract і smoke tests.
15. Додати Render configuration, production settings і deployment smoke checks.
16. Провести security review, performance checks і PR review перед release.

## Constitution Check — Post-Design

- Модульність і service layer: PASS.
- PostgreSQL та Django ORM: PASS.
- Authentication, Groups, Permissions і server-side access control: PASS.
- Безпечна автоматична модерація без ML у MVP: PASS.
- Тести критичних шляхів: PASS.
- Документація українською та англійські технічні ідентифікатори: PASS.
- REST-ready architecture і Render deployment: PASS.
- Порушень конституції немає.

## Complexity Tracking

| Рішення | Обґрунтування | Простіша альтернатива |
|---|---|---|
| Окремий `dashboard` | Потрібні редакційні та moderation workflow, яких недостатньо в Admin | Лише Django Admin не дає потрібного UX і черг |
| Окремий `moderation` | Правила, санкції, аудит і майбутні adapters мають власну межу | Логіка в `comments` створила б надмірну зв'язаність |
| DRF contracts | Потрібна майбутня розширюваність API | Лише HTML не забезпечує стабільних інтеграцій |
