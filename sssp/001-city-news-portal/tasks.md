---

description: "Завдання реалізації порталу новин міста"
---

# Tasks: Портал новин міста

**Input**: Design documents from `/specs/001-city-news-portal/`

**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`,
`contracts/`, `quickstart.md`

**Тести**: Тестові завдання включено для критично важливої функціональності
відповідно до специфікації та конституції проєкту.

## Phase 1: Setup

**Мета**: Створити відтворюваний Django-проєкт із PostgreSQL, Docker і
розділеними production settings.

- [X] T001 Створити базову структуру Django-проєкту в `manage.py`, `config/`, `apps/`, `templates/`, `static/` і `tests/`
- [X] T002 Додати Django, Django REST Framework, PostgreSQL driver і WhiteNoise до `requirements/base.txt`
- [X] T003 [P] Додати локальні залежності до `requirements/local.txt`
- [X] T004 [P] Додати production-залежності до `requirements/production.txt`
- [X] T005 [P] Створити Python 3.12+ `Dockerfile`
- [X] T006 [P] Створити `docker-compose.yml` з Django service і PostgreSQL service
- [X] T007 [P] Створити `.env.example` і правила секретів у `.gitignore`
- [X] T008 Налаштувати `config/settings/base.py`, `config/settings/local.py` і `config/settings/production.py`
- [X] T009 Налаштувати `config/asgi.py`, `config/wsgi.py` і базовий `config/urls.py`

---

## Phase 2: Foundational

**Мета**: Реалізувати спільні компоненти, які блокують user stories.

**Критично**: user story tasks не починаються до завершення цієї фази.

- [X] T010 [P] Створити Django applications `core`, `users`, `materials`, `comments`, `saved`, `recommendations`, `moderation`, `dashboard`, `settings_app`, `importers` у `apps/`
- [X] T011 Створити `CustomUser` на основі `AbstractUser` у `apps/users/models.py` і налаштувати `AUTH_USER_MODEL` у `config/settings/base.py`
- [X] T012 Створити початкові міграції та PostgreSQL connection configuration у `apps/users/migrations/` і `config/settings/base.py`
- [X] T013 [P] Реалізувати health endpoint і базові спільні утиліти в `apps/core/views.py`, `apps/core/urls.py` і `apps/core/utils.py`
- [X] T014 [P] Створити responsive base template і static entrypoints у `templates/base.html`, `static/css/base.css` і `static/js/base.js`
- [X] T015 [P] Створити error handlers і безпечне логування без секретів у `apps/core/errors.py` і `config/settings/base.py`
- [X] T016 Створити permission mixins і централізовану перевірку активного бану в `apps/users/permissions.py` і `apps/users/services.py`
- [X] T017 Створити management command для групи `Portal Administrators` у `apps/users/management/commands/create_portal_admin_group.py`
- [X] T018 Налаштувати root routing і application namespaces у `config/urls.py`
- [X] T019 [P] Створити test settings і спільні factories у `tests/conftest.py` та `tests/factories.py`
- [X] T020 [P] Налаштувати production security, environment validation і WhiteNoise у `config/settings/production.py`

**Checkpoint**: Django, PostgreSQL, `CustomUser`, authentication foundation,
permissions, routing і базовий UI готові.

---

## Phase 3: User Story 1 — Перегляд і пошук матеріалів (P1) 🎯 MVP

**Мета**: Гість переглядає доступні матеріали, категорії, теги та виконує
пошук через людиночитабельні URL.

**Незалежна перевірка**: Створити `published`, `draft` і `archived`
матеріали з різними категоріями та тегами; перевірити `/news/{slug}/`,
списки, пошук і allowlist sorting.

### Тести User Story 1

- [X] T021 [P] [US1] Додати integration tests головної сторінки та списків у `tests/integration/test_material_pages.py`
- [X] T022 [P] [US1] Додати tests доступу до published, draft і archived матеріалів у `tests/integration/test_material_access.py`
- [X] T023 [P] [US1] Додати tests генерації унікальних slug у `apps/materials/tests/test_slug_generation.py`
- [X] T024 [P] [US1] Додати tests search service і allowlist sorting у `apps/materials/tests/test_search.py`
- [X] T025 [P] [US1] Додати tests атомарного збільшення `view_count` конкурентним ORM update у `apps/materials/tests/test_view_count.py`

### Реалізація User Story 1

- [X] T026 [P] [US1] Створити `Category`, `Tag` і `Material` у `apps/materials/models.py` з `slug`, nullable `author/category`, індексами та constraints
- [X] T027 [P] [US1] Створити міграції material models у `apps/materials/migrations/`
- [X] T028 [US1] Реалізувати slugification і collision suffix service у `apps/materials/services.py`
- [X] T029 [US1] Реалізувати `MaterialQueryService` для доступу, фільтрації й allowlist sorting у `apps/materials/services.py`
- [X] T030 [US1] Реалізувати `SearchService` на Django ORM з `Q`-умовами у `apps/materials/search.py`
- [X] T031 [US1] Реалізувати atomic view counter service через `F("view_count") + 1` у `apps/materials/services.py`
- [X] T032 [US1] Створити views і URL-и home, списків, категорій, тегів, пошуку та `/news/{slug}/` у `apps/materials/views.py` і `apps/materials/urls.py`
- [X] T033 [US1] Створити templates матеріалів у `templates/materials/`
- [X] T034 [US1] Створити read-only DRF serializers, viewsets і маршрути у `apps/materials/api/`
- [X] T035 [US1] Зареєструвати `Material`, `Category` і `Tag` у `apps/materials/admin.py`

**Checkpoint**: Гість може читати лише доступні матеріали та знаходити їх за
назвою, анонсом або текстом.

---

## Phase 4: User Story 2 — Реєстрація та особисті дії читача (P1)

**Мета**: Користувач реєструється, входить, переглядає профіль, зберігає
матеріали й надсилає коментарі.

**Незалежна перевірка**: Пройти registration/login/logout, додати й видалити
збереження, створити непорожній коментар і перевірити обмеження гостя та бану.

### Тести User Story 2

- [X] T036 [P] [US2] Додати integration tests registration, login, logout і profile у `tests/integration/test_authentication.py`
- [X] T037 [P] [US2] Додати permission tests guest, authenticated і banned user у `tests/integration/test_user_permissions.py`
- [X] T038 [P] [US2] Додати tests unique constraint saved materials у `apps/saved/tests/test_saved_services.py`
- [X] T039 [P] [US2] Додати tests валідації непорожнього коментаря у `apps/comments/tests/test_comment_validation.py`
- [X] T040 [P] [US2] Додати tests збереження коментаря після видалення `CustomUser` у `apps/comments/tests/test_comment_audit.py`

### Реалізація User Story 2

- [X] T041 [US2] Створити registration, login, logout і profile forms/views у `apps/users/forms.py`, `apps/users/views.py` і `apps/users/urls.py`
- [X] T042 [P] [US2] Створити `SavedMaterial` з unique constraint у `apps/saved/models.py`
- [X] T043 [P] [US2] Створити `Comment` зі статусами, nullable user і moderation fields у `apps/comments/models.py`
- [X] T044 [US2] Створити міграції `SavedMaterial` і `Comment` у `apps/saved/migrations/` та `apps/comments/migrations/`
- [X] T045 [US2] Реалізувати `SavedMaterialService` у `apps/saved/services.py`
- [X] T046 [US2] Реалізувати comment creation service і validation у `apps/comments/services.py` та `apps/comments/validators.py`
- [X] T047 [US2] Створити saved materials і comments views, forms, URLs і templates у `apps/saved/` та `apps/comments/`
- [X] T048 [US2] Додати DRF endpoints saved materials і comment creation у `apps/saved/api/` та `apps/comments/api/`
- [X] T049 [US2] Додати відображення «Користувач видалений» для nullable comment author у `templates/comments/`
- [X] T050 [US2] Додати active-ban guard до всіх особистих дій у `apps/users/permissions.py`

**Checkpoint**: Не заблокований authenticated user виконує особисті дії, а
видалення користувача не видаляє його коментарі.

---

## Phase 5: User Story 4 — Керування порталом адміністратором (P1)

**Мета**: Адміністратор керує матеріалами, permissions, users, статистикою і
глобальними налаштуваннями.

**Незалежна перевірка**: Користувач із групи `Portal Administrators` виконує
дозволені дії, а користувач без permission отримує відмову без зміни даних.

### Тести User Story 4

- [X] T051 [P] [US4] Додати permission tests групи `Portal Administrators` у `tests/integration/test_admin_permissions.py`
- [X] T052 [P] [US4] Додати tests material draft/publish/archive workflow у `tests/integration/test_material_workflow.py`
- [X] T053 [P] [US4] Додати tests singleton `SiteSettings`, `CheckConstraint` і `updated_by` у `apps/settings_app/tests/test_site_settings.py`
- [X] T054 [P] [US4] Додати tests `SET_NULL` для author, category і ban audit у `tests/integration/test_deletion_policies.py`

### Реалізація User Story 4

- [X] T055 [US4] Реалізувати editorial forms і service для draft, publish та archive у `apps/materials/forms.py` і `apps/materials/services.py`
- [X] T056 [US4] Створити `SiteSettings` із `singleton_key`, `CheckConstraint`, validators і nullable `updated_by` у `apps/settings_app/models.py`
- [X] T057 [US4] Створити міграції SiteSettings і database constraints у `apps/settings_app/migrations/`
- [X] T058 [US4] Реалізувати `SiteSettingsService` з transactional `get_or_create(default)` у `apps/settings_app/services.py`
- [X] T059 [US4] Додати global theme context processor у `apps/settings_app/context_processors.py`
- [X] T060 [US4] Створити dashboard views, permissions, forms і templates у `apps/dashboard/`
- [X] T061 [US4] Налаштувати Django Admin registrations у `apps/*/admin.py`
- [X] T062 [US4] Реалізувати `StatisticsService` для views, comments, saves і moderation metrics у `apps/dashboard/services.py`
- [X] T063 [US4] Додати CSS variables і responsive theme settings у `static/css/theme.css`

---

## Phase 6: User Story 6 — Ознайомлення з правилами сайту (P1)

**Мета**: Показувати всім один активний текст публічних правил і дозволити
адміністратору оновлювати його без зміни коду.

**Незалежна перевірка**: Відкрити правила в усіх ролях, перевірити навігацію,
singleton constraints і адміністративне редагування.

### Тести User Story 6

- [X] T064 [P] [US6] Додати smoke tests публічної сторінки правил у `tests/smoke/test_site_rules.py`
- [X] T065 [P] [US6] Додати tests `SiteRule` singleton `CheckConstraint` у `apps/moderation/tests/test_site_rule_constraints.py`
- [X] T066 [P] [US6] Додати permission tests редагування правил у `apps/moderation/tests/test_site_rules_permissions.py`

### Реалізація User Story 6

- [X] T067 [US6] Створити `SiteRule` із `singleton_key`, `unique=True` і `CheckConstraint` у `apps/moderation/models.py`
- [X] T068 [US6] Створити міграцію SiteRule singleton constraints у `apps/moderation/migrations/`
- [X] T069 [US6] Реалізувати public SiteRule view і transactional update service у `apps/moderation/views.py` та `apps/moderation/services.py`
- [X] T070 [US6] Створити SiteRule URLs, template і navigation link у `apps/moderation/urls.py`, `templates/moderation/site_rules.html` і `templates/base.html`
- [X] T071 [US6] Додати public/admin SiteRule contract у `apps/moderation/api/`

---

## Phase 7: User Story 7 — Автоматична та ручна модерація коментарів (P1)

**Мета**: Автоматично перевіряти коментарі пояснюваними правилами, зберігати
історію та підтримувати ручні override, санкції і бани.

**Незалежна перевірка**: Перевірити clean, low, medium, high, critical,
duplicate, rate limit, repeated characters, idempotency та audit after deletion.

### Тести User Story 7

- [X] T072 [P] [US7] Додати unit tests normalizer і rule evaluators у `apps/moderation/tests/test_rules.py`
- [X] T073 [P] [US7] Додати tests `SanctionPolicyService` для low, medium, high escalation і critical manual review у `apps/moderation/tests/test_sanctions.py`
- [X] T074 [P] [US7] Додати tests Ban conditional unique constraint і concurrent creation handling у `apps/moderation/tests/test_ban_constraints.py`
- [X] T075 [P] [US7] Додати tests `ModerationResultRule` із `PROTECT` для історичного `ModerationRule` у `apps/moderation/tests/test_rule_audit.py`
- [X] T076 [P] [US7] Додати tests global unique `idempotency_key` для HTTP retry і повторного аналізу у `apps/moderation/tests/test_idempotency.py`
- [X] T077 [P] [US7] Додати integration tests comment lifecycle і automatic moderation у `tests/integration/test_moderation_flow.py`
- [X] T078 [P] [US7] Додати contract tests moderation API, statuses і permission failures у `tests/contract/test_moderation_api.py`

### Реалізація User Story 7

- [X] T079 [US7] Створити `SanctionPolicy`, `ModerationRule`, `ModerationResult`, `ModerationResultRule`, `Violation`, `ModerationAction` і `Ban` у `apps/moderation/models.py`
- [X] T080 [US7] Додати `revoked_at`, `revoked_by`, nullable `Ban.user` і conditional unique active-ban constraint у `apps/moderation/models.py`
- [X] T081 [US7] Створити moderation migrations для моделей, constraints і audit policies у `apps/moderation/migrations/`
- [X] T082 [US7] Реалізувати normalizer, prohibited words, regex, duplicate, rate-limit і repeated-character evaluators у `apps/moderation/rules.py`
- [X] T083 [US7] Реалізувати `ModerationService` із normalized `ModerationResultRule` persistence у `apps/moderation/services.py`
- [X] T084 [US7] Реалізувати `SanctionPolicyService` з configurable threshold, window, duration і decision mode у `apps/moderation/services.py`
- [X] T085 [US7] Реалізувати automatic/manual Ban creation, expiry, revoke, change, cancel і unban у `apps/users/services.py` та `apps/moderation/services.py`
- [X] T086 [US7] Реалізувати глобально унікальний `idempotency_key` і deterministic key generation у `apps/moderation/services.py`
- [X] T087 [US7] Реалізувати manual moderation queue, review actions і `moderation_locked` у `apps/dashboard/views.py` та `apps/moderation/services.py`
- [X] T088 [US7] Реалізувати CRUD для `ModerationRule` і `SanctionPolicy`, заборонивши фізичне видалення використаних rules у `apps/dashboard/` та `apps/moderation/admin.py`
- [X] T089 [US7] Реалізувати moderation statistics у `apps/dashboard/services.py` і `apps/dashboard/views.py`
- [X] T090 [US7] Створити public/user/admin moderation endpoints за `contracts/moderation-api.md` у `apps/moderation/api/`
- [X] T091 [US7] Додати status, violation explanation і sanction messages до `templates/comments/` і `templates/dashboard/moderation/`

---

## Phase 8: User Story 3 — Персоналізована стрічка (P2)

**Мета**: Формувати прозорі рекомендації з `ViewHistory`, тегів, категорій,
`view_count` і `published_at`.

**Незалежна перевірка**: Створити history та матеріали, перевірити scoring,
freshness, popularity, fallback і дедуплікацію подій.

### Тести User Story 3

- [X] T092 [P] [US3] Додати unit tests scoring tag/category/popularity/freshness у `apps/recommendations/tests/test_scoring.py`
- [X] T093 [P] [US3] Додати integration tests recommendation feed і fallback у `tests/integration/test_recommendations.py`
- [X] T094 [P] [US3] Додати tests ViewHistory service deduplication без `deduplication_key` у `apps/recommendations/tests/test_view_history.py`

### Реалізація User Story 3

- [X] T095 [US3] Створити `ViewHistory` з індексами `user, viewed_at` і `material, viewed_at` у `apps/recommendations/models.py`
- [X] T096 [US3] Створити міграцію `ViewHistory` у `apps/recommendations/migrations/`
- [X] T097 [US3] Реалізувати `ViewHistoryService` із перевіркою останнього перегляду в налаштованому інтервалі у `apps/recommendations/services.py`
- [X] T098 [US3] Реалізувати `RecommendationService` з формулою `tag_score + category_score + popularity_score + freshness_score` у `apps/recommendations/services.py`
- [X] T099 [US3] Створити recommendation view, template і DRF endpoint у `apps/recommendations/views.py`, `templates/recommendations/` і `apps/recommendations/api/`

---

## Phase 9: User Story 5 — Імпорт матеріалів із зовнішніх джерел (P2)

**Мета**: Додавати RSS/Atom sources, отримувати preview і створювати не більше
одного локального `Material` для кожного `ImportedMaterial`.

**Незалежна перевірка**: Перевірити RSS/Atom preview, deduplication,
`last_fetched_at`, failed status, безпечний `error_message` і `OneToOneField`.

### Тести User Story 5

- [X] T100 [P] [US5] Додати unit tests RSS/Atom adapters у `apps/importers/tests/test_adapters.py`
- [X] T101 [P] [US5] Додати tests import status transitions і safe error message у `apps/importers/tests/test_import_states.py`
- [X] T102 [P] [US5] Додати integration tests preview, transactional import і deduplication у `tests/integration/test_importers.py`
- [X] T103 [P] [US5] Додати tests `ImportedMaterial 1──0..1 Material` і source constraints у `apps/importers/tests/test_imported_material_constraints.py`

### Реалізація User Story 5

- [X] T104 [P] [US5] Створити `ExternalSource` з `source_type`, `last_fetched_at` і URL validation у `apps/importers/models.py`
- [X] T105 [P] [US5] Створити `ImportedMaterial` із `JSONField raw_data`, statuses, nullable `material` і `error_message` у `apps/importers/models.py`
- [X] T106 [US5] Створити міграції `ExternalSource` та `ImportedMaterial` у `apps/importers/migrations/`
- [X] T107 [US5] Реалізувати RSS/Atom adapter interface з timeout і response size limit у `apps/importers/adapters.py`
- [X] T108 [US5] Реалізувати `ImportService` з preview, canonical URL, deduplication, safe errors і `last_fetched_at` у `apps/importers/services.py`
- [X] T109 [US5] Створити dashboard views, forms і templates для source management та preview у `apps/importers/views.py` і `templates/importers/`

---

## Phase 10: Polish & Cross-Cutting Concerns

**Мета**: Завершити API, документацію, security, deployment і наскрізну
перевірку.

- [X] T110 [P] Створити `render.yaml` із web service, PostgreSQL і release command у корені репозиторію
- [X] T111 [P] Додати security tests для CSRF, hostile input, permissions, password handling і secret leakage у `tests/security/`
- [X] T112 [P] Додати smoke tests home, lists, detail, rules, login, dashboard і health у `tests/smoke/`
- [X] T113 Налаштувати DRF root routing, pagination і serializers у `config/urls.py` та `apps/*/api/`
- [X] T114 Оновити `README.md` командами локального запуску, міграцій, тестів і Render deployment
- [X] T115 Оновити `specs/001-city-news-portal/quickstart.md` фактичними командами і результатами перевірок
- [X] T116 Запустити повний unit, integration, contract і smoke test suite у `tests/`
- [X] T117 Перевірити ORM queries, індекси, atomic counters, sorting allowlist і performance targets у `apps/` та `tests/`
- [X] T118 Виконати фінальну перевірку відповідності `constitution.md`, `spec.md`, `plan.md`, `data-model.md`, `contracts/` і `quickstart.md`

---

## Залежності та порядок виконання

### Залежності фаз

- **Setup**: без залежностей.
- **Foundational**: залежить від Setup і блокує всі user stories.
- **US1**: залежить від Foundational; створює базові `Material`, `Category`,
  `Tag` і URL.
- **US2**: залежить від Foundational та моделей `Material` з US1.
- **US4**: залежить від Foundational і US1; забезпечує адміністративний workflow.
- **US6**: залежить від Foundational; може виконуватися паралельно з US1.
- **US7**: залежить від US2 для `Comment` і від Foundational для permissions.
- **US3**: залежить від US1 і US2.
- **US5**: залежить від US1 і US4 для draft material та dashboard.
- **Polish**: залежить від усіх потрібних user stories.

### Граф залежностей

```text
Setup
  ↓
Foundational
  ├── US1 ──┬── US2 ──┬── US7
  │         │         └── US3
  ├── US4 ──┴── US5
  └── US6
```

### Паралельні можливості

- T003–T007 можуть виконуватися паралельно після узгодження базової структури.
- T013–T015 і T019–T020 можуть виконуватися паралельно.
- Тестові групи кожної user story з `[P]` не залежать одна від одної.
- US1 і US6 можуть виконуватися паралельно після Foundational.
- Після стабілізації US1 окремі розробники можуть паралельно виконувати US2,
  US4 і підготовку US7.
- T092–T094 та T100–T103 можуть виконуватися паралельно в межах відповідних
  фаз.

## Незалежні критерії готовності

- **US1**: guest відкриває матеріал за slug, бачить лише доступний контент,
  пошук працює, а view counter інкрементується атомарно.
- **US2**: authenticated non-banned user може зареєструватися, увійти,
  зберегти матеріал один раз і створити непорожній comment.
- **US4**: permission перевіряється на сервері, editorial workflow працює,
  `SiteSettings` має один database-valid singleton.
- **US6**: правила доступні всім, а `SiteRule` не допускає іншого singleton key.
- **US7**: moderation створює нормалізований audit, не видаляє використані
  rules, застосовує конфігуровані sanctions та підтримує idempotency.
- **US3**: `RecommendationService` використовує всі п’ять визначених джерел і
  має детермінований fallback.
- **US5**: RSS/Atom import підтримує preview, safe errors, `last_fetched_at`,
  deduplication і `ImportedMaterial 1──0..1 Material`.

## Стратегія реалізації

### Рекомендований MVP

1. Завершити Setup і Foundational.
2. Реалізувати US1 для публічного перегляду та пошуку.
3. Реалізувати базові registration/login і saved/comment flows з US2.
4. Реалізувати US6 для публічних правил.
5. Реалізувати US7 для clean comments і конфігурованої moderation.
6. Перевірити PostgreSQL constraints, quickstart і deployment smoke.

### Інкрементальна доставка

1. US1 → публічний портал.
2. US2 → authenticated actions.
3. US6 і US7 → правила та модерація.
4. US4 → повний адміністративний workflow.
5. US3 → персоналізована стрічка.
6. US5 → RSS/Atom import.
7. Polish → API, Render і фінальна перевірка.

## Примітки

- `[P]` означає, що завдання можна виконувати паралельно без конфлікту
  незавершених залежностей.
- `[USn]` обов’язково використовується лише в user story phases.
- Кожне завдання містить конкретний шлях до файлу або каталогу.
- Усі програмні ідентифікатори та технічні шляхи англійською мовою.
- Пояснення, документація й повідомлення для користувача українською мовою.

