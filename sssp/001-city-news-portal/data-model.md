# Модель даних: Портал новин міста

Усі сутності зберігаються в PostgreSQL через Django ORM. Програмні
ідентифікатори, назви полів і значення статусів є англійською мовою.
Описані нижче `ForeignKey`, `ManyToManyField`, індекси та обмеження є
частиною контракту моделі даних.

## ER-зв'язки

```text
CustomUser 1──0..N Material
CustomUser 1──0..N Comment
CustomUser 1──N SavedMaterial N──1 Material
CustomUser 1──N ViewHistory N──1 Material
CustomUser 1──0..N Ban
CustomUser 1──0..N Violation
CustomUser 1──0..N ModerationAction
CustomUser 1──0..N SiteRule
CustomUser 1──0..N SiteSettings

Category 1──0..N Material
Material N──N Tag
Material 1──N Comment

Comment 1──N ModerationResult
Comment 1──N Violation
ModerationResult N──N ModerationRule
ModerationRule N──1 SanctionPolicy
Violation 1──N ModerationAction
ModerationRule 1──N ModerationAction

ExternalSource 1──N ImportedMaterial
ImportedMaterial 1──0..1 Material
```

`SiteSettings` є глобальним singleton-записом порталу, а не персональними
налаштуваннями користувача. `SiteRule` є окремим публічним текстом правил і
не замінює внутрішні `ModerationRule`.

## Основні сутності

### CustomUser

`CustomUser` створюється від `AbstractUser` з початку проєкту та використовується
через `AUTH_USER_MODEL`. Окрему модель `Profile` у v1 не створювати, оскільки
специфікація не визначає обов'язкових додаткових полів профілю.

Користувач може бути видалений або анонімізований згідно з політикою
збереження аудиту. Залежні матеріали, коментарі, порушення, дії модерації та
бани не повинні видалятися каскадно.

### Material

Універсальна модель для новин і статей.

Поля:

- `material_type` — `news` або `article`;
- `title`;
- `slug`;
- `excerpt`;
- `body`;
- `author` — nullable `ForeignKey` до `CustomUser`;
- `created_at`;
- `published_at`;
- `updated_at`;
- `status` — `draft`, `published`, `archived`;
- `access_level` — відкритий або доступний авторизованим користувачам;
- `image`;
- `view_count` — невід'ємний лічильник переглядів;
- `category` — nullable `ForeignKey` до `Category`;
- `tags` — `ManyToManyField` до `Tag`.

`slug` унікальний, індексується та використовується для людиночитабельного
URL, наприклад `/news/important-city-news/`. Він генерується з `title` через
стабільну slugification-функцію. Якщо slug уже існує, додається числовий
суфікс: `city-news`, `city-news-2`, `city-news-3`. Генерація виконується в
сервісному шарі або моделі перед збереженням із повторною перевіркою
унікальності на рівні бази даних.

Обмеження та індекси:

- `slug` — `unique=True`, `db_index=True`;
- індекс `status, published_at`;
- індекс `material_type, published_at`;
- індекс `author`;
- індекс `category`;
- індекс `view_count`;
- `author` використовує `on_delete=SET_NULL`, `null=True`, `blank=True`;
- `category` використовує `on_delete=SET_NULL`, `null=True`, `blank=True`.

Якщо автора видалено, матеріал зберігається, а інтерфейс показує нейтральне
значення на кшталт «Автор видалений». Ідентифікаційні дані видаленого автора
не відновлюються з матеріалу.

`view_count` збільшується лише атомарним ORM-оновленням на кшталт
`Material.objects.filter(pk=material.pk).update(view_count=F("view_count") + 1)`.
Заборонено використовувати шаблон `material.view_count += 1` разом із
`save()`, оскільки він втрачає інкременти за конкурентних запитів.

### Category

Поля:

- `name`;
- `slug`;
- `description`;
- `created_at`;
- `updated_at`.

`name` і `slug` унікальні. Видалення категорії використовує
`on_delete=SET_NULL` на зв'язку з `Material`; матеріали не видаляються, а
втрачають категорію.

### Tag

Поля:

- `name`;
- `slug`;
- `created_at`;
- `updated_at`.

`name` і `slug` унікальні. `Material.tags` реалізується через
`ManyToManyField`, а видалення тегу не видаляє матеріали.

### Comment

Поля:

- `user` — nullable `ForeignKey` до `CustomUser`;
- `material` — `ForeignKey` до `Material`;
- `body`;
- `status` — `pending`, `published`, `hidden`, `deleted`, `rejected`;
- `created_at`;
- `updated_at`;
- `moderation_locked`;
- `deleted_at`.

`user` використовує `on_delete=SET_NULL`, `null=True`, `blank=True`.
Коментар залишається в системі після видалення користувача, а інтерфейс
показує «Користувач видалений» або анонімізований підпис.

`material` використовує `on_delete=PROTECT`, щоб видалення матеріалу не
зруйнувало коментарі та історію модерації. Для приховування матеріалу
використовуються його статуси, а не каскадне видалення.

Після обрізання пробілів `body` не може бути порожнім. Статус змінюється через
дозволений workflow модерації.

### SavedMaterial

Поля:

- `user` — `ForeignKey` до `CustomUser`;
- `material` — `ForeignKey` до `Material`;
- `created_at`.

Обидва зв'язки використовують `on_delete=CASCADE`, оскільки це персональна
поточна дія, а не аудит. Унікальне обмеження на пару `user, material`
захищає від дублювання збереження.

### ViewHistory

Поля:

- `user` — `ForeignKey` до `CustomUser`;
- `material` — `ForeignKey` до `Material`;
- `viewed_at`.

`user` і `material` використовують `on_delete=CASCADE`, оскільки це
персоналізована історія, яка не є модераційним аудитом. Повторні перегляди
дедуплікуються `ViewHistoryService` через перевірку останнього запису в
налаштованому часовому інтервалі. Окреме поле `deduplication_key` у MVP не
потрібне.

Рекомендовані індекси: `user, viewed_at`, `material, viewed_at`.

### Ban

Поля:

- `user` — nullable `ForeignKey` до `CustomUser` (`null=True`, `blank=True`);
- `reason`;
- `source` — `automatic` або `administrator`;
- `started_at`;
- `ends_at`, nullable для постійного бану;
- `status` — `active`, `expired`, `revoked`;
- `created_by` — nullable `ForeignKey` до `CustomUser`;
- `violation` — nullable `ForeignKey` до `Violation`;
- `revoked_at`, nullable;
- `revoked_by` — nullable `ForeignKey` до `CustomUser`.

`user` використовує `on_delete=SET_NULL`, `null=True`, `blank=True`, щоб
видалення користувача не руйнувало історію банів. `created_by`, `revoked_by` і `violation`
використовують `on_delete=SET_NULL`.

На рівні PostgreSQL створюється conditional unique constraint:

```python
models.UniqueConstraint(
    fields=("user",),
    condition=models.Q(status="active"),
    name="unique_active_ban_per_user",
)
```

Він гарантує не більше одного активного бану для користувача. Записи
`expired` і `revoked` зберігаються без обмеження кількості. Сервіс створення
бану працює в транзакції та обробляє `IntegrityError`, який може виникнути
через одночасні запити; у разі конфлікту повертається вже наявний активний
бан або зрозуміла помилка без дублювання санкції.

### SiteRule

`SiteRule` — публічні правила сайту, які бачать усі користувачі. Вони
описують заборону образ, нецензурної лексики, спаму, флуду, дублікатів,
небажаних матеріалів і можливі наслідки порушення.

Поля:

- `singleton_key` — фіксоване значення `default`;
- `title`;
- `body`;
- `created_by` — nullable `ForeignKey` до `CustomUser`;
- `created_at`;
- `published_at`;
- `updated_at`.

`created_by` використовує `on_delete=SET_NULL`. `singleton_key` має
`unique=True` і забезпечує database-level обмеження не більше одного
логічного запису та додатковий `CheckConstraint`:

```python
models.CheckConstraint(
    condition=models.Q(singleton_key="default"),
    name="site_rule_singleton_key_default",
)
```

Унікальність гарантує не більше одного запису, а check constraint забороняє
будь-яке значення, крім `default`. Сервіс у транзакції використовує
`get_or_create(singleton_key="default")` і не приймає інші ключі. У v1
зберігається один активний текст без чернеток і версій.

### SanctionPolicy

`SanctionPolicy` — окрема структурована та повторно використовувана
конфігурація санкцій.

Поля:

- `name`;
- `severity` — `low`, `medium`, `high`, `critical`;
- `threshold`;
- `window`;
- `action_type`;
- `duration`;
- `decision_mode` — `automatic` або `manual_review`;
- `is_active`;
- `created_by` — nullable `ForeignKey` до `CustomUser`;
- `created_at`;
- `updated_at`.

`created_by` використовує `on_delete=SET_NULL`. `ModerationRule` посилається
на політику через nullable `ForeignKey` із `on_delete=PROTECT`, щоб активну
або історично використану політику не можна було видалити. Неактивна політика
не застосовується до нових перевірок.

### ModerationRule

`ModerationRule` — внутрішнє технічне правило автоматичної перевірки
коментарів. Воно не є публічним списком правил сайту і не повинно дублювати
текст `SiteRule`.

Приклади типів:

- `prohibited_word`;
- `regex`;
- `duplicate`;
- `rate_limit`;
- `repeated_character`.

Поля:

- `name`;
- `rule_type`;
- `pattern`;
- `severity`;
- `priority`;
- `is_active`;
- `description`;
- `sanction_policy` — `ForeignKey` до `SanctionPolicy`;
- `created_by` — nullable `ForeignKey` до `CustomUser`;
- `created_at`;
- `updated_at`.

`sanction_policy` використовує `on_delete=PROTECT`, `created_by` —
`on_delete=SET_NULL`. Неактивні правила не застосовуються до нових
коментарів. Фізичне видалення правила, яке використане в історії,
заборонене; адміністратор деактивує його через `is_active=False`.

### ModerationResult

Поля:

- `comment` — `ForeignKey` до `Comment`;
- `decision` — `published`, `pending`, `hidden`, `rejected`;
- `normalized_hash`;
- `severity`, nullable;
- `source` — `automatic` або `administrator`;
- `created_at`.

`comment` використовує `on_delete=PROTECT`, щоб результати перевірок
зберігалися разом з історією коментаря.

Спрацьовані правила не зберігаються як список ідентифікаторів. Для
нормалізованого зв'язку використовується проміжна модель
`ModerationResultRule`.

### ModerationResultRule

Поля:

- `moderation_result` — `ForeignKey` до `ModerationResult`;
- `moderation_rule` — `ForeignKey` до `ModerationRule`;
- `match_details`, nullable;

Обмеження: унікальна пара `moderation_result, moderation_rule`.
`moderation_result` використовує `on_delete=CASCADE`, оскільки проміжний
запис не має самостійного життєвого циклу. `moderation_rule` використовує
`on_delete=PROTECT`, щоб фізичне видалення використаного правила не руйнувало
історію автоматичної модерації.

### Violation

У MVP `Violation` модерує лише коментарі. Generic relation не додається
передчасно.

Поля:

- `user` — nullable `ForeignKey` до `CustomUser`;
- `comment` — `ForeignKey` до `Comment`;
- `violation_type`;
- `description`;
- `severity` — `low`, `medium`, `high`, `critical`;
- `source` — `automatic` або `administrator`;
- `review_status` — `open`, `confirmed`, `dismissed`, `resolved`;
- `created_at`;
- `reviewed_at`, nullable;
- `reviewed_by` — nullable `ForeignKey` до `CustomUser`.

`user`, `reviewed_by` використовують `on_delete=SET_NULL`. `comment`
використовує `on_delete=PROTECT`, щоб історія порушення не зникала.
`object_type/object_id` і `GenericForeignKey` залишаються майбутнім
розширенням.

### ModerationAction

Поля:

- `user` — nullable `ForeignKey` до `CustomUser`;
- `comment` — nullable `ForeignKey` до `Comment`;
- `violation` — nullable `ForeignKey` до `Violation`;
- `moderation_rule` — nullable `ForeignKey` до `ModerationRule`;
- `action_type` — `warning`, `hide_comment`, `reject_comment`,
  `temporary_ban`, `permanent_ban`, `unban`, `restore_comment`,
  `cancel_sanction`, `change_sanction`;
- `source` — `automatic` або `administrator`;
- `reason`;
- `duration`, nullable;
- `supersedes_action`, nullable self-reference;
- `created_by` — nullable `ForeignKey` до `CustomUser`;
- `created_at`;
- `idempotency_key`.

`user`, `created_by`, `violation` і `comment` використовують `on_delete=SET_NULL`,
щоб адміністративний та модераційний аудит не руйнувався. `moderation_rule`
використовує `on_delete=PROTECT`, оскільки правило, використане в дії, має
залишатися доступним для аудиту; його потрібно деактивувати, а не видаляти.
`supersedes_action` використовує `on_delete=SET_NULL`, зберігаючи дію навіть
після вилучення пов'язаної старої дії.

`idempotency_key` є обов'язковим, має `unique=True` і генерується для кожної
логічної модераційної дії. Повторний HTTP-запит, повторний запуск
автоматичної модерації або retry використовує той самий ключ і не створює
другу дію. Окремий nullable key і conditional constraint для MVP не потрібні.

### SiteSettings

`SiteSettings` — глобальні налаштування оформлення всього порталу, а не
налаштування окремого користувача.

Поля:

- `singleton_key` — фіксоване значення, наприклад `default`;
- `background_color`;
- `text_color`;
- `base_font_size`;
- `updated_by` — nullable `ForeignKey` до `CustomUser`;
- `created_at`;
- `updated_at`.

`updated_by` використовує `on_delete=SET_NULL` і містить адміністратора,
який востаннє змінив налаштування. `singleton_key` має `unique=True` і
додатковий `CheckConstraint`:

```python
models.CheckConstraint(
    condition=models.Q(singleton_key="default"),
    name="site_settings_singleton_key_default",
)
```

Унікальність гарантує не більше одного запису, а check constraint забороняє
інші ключі. Сервіс у транзакції використовує
`get_or_create(singleton_key="default")`, а адміністративне permission
перевіряється до зміни запису.

### ExternalSource

`ExternalSource` містить мінімальну конфігурацію RSS або Atom джерела.

Поля:

- `name`;
- `url` — URL вебсайту джерела;
- `feed_url` — URL RSS або Atom feed;
- `source_type` — `rss` або `atom`;
- `is_active`;
- `last_fetched_at`, nullable;
- `created_at`;
- `updated_at`.

Для MVP дозволені лише `rss` і `atom`. Додаткові credentials, webhook-и,
планувальники та специфічні налаштування провайдерів не додаються.
`feed_url` перевіряється як URL відповідного типу.

### ImportedMaterial

`ImportedMaterial` зберігає отриманий зовнішній запис до рішення
адміністратора про створення локального `Material`.

Поля:

- `external_source` — `ForeignKey` до `ExternalSource`;
- `external_id`;
- `title`;
- `url`;
- `published_at`, nullable;
- `raw_data` — `JSONField`;
- `status` — `fetched`, `previewed`, `approved`, `rejected`, `imported`,
  `failed`;
- `imported_at`, nullable до фактичного створення `Material`;
- `material` — nullable `OneToOneField` до `Material`;
- `error_message`, nullable.

`external_source` використовує `on_delete=PROTECT`, щоб не втрачати
походження імпортованих даних. `material` використовує `on_delete=SET_NULL`,
щоб видалення або архівування локального матеріалу не видаляло provenance.
`OneToOneField` означає кардинальність `ImportedMaterial 1──0..1 Material`:
зовнішній запис може існувати без локального матеріалу, але не може створити
другий пов'язаний матеріал.

Унікальність `(external_source, external_id)` є основним захистом від
повторного імпорту, коли `external_id` наданий. Поле `url` зберігає
нормалізований canonical URL; якщо `external_id` відсутній, унікальність
перевіряється за парою `(external_source, url)`. Database constraints не
повинні забороняти кілька записів із `NULL` у `external_id`.

Workflow:

```text
ExternalSource
→ отримання feed
→ ImportedMaterial(status=fetched)
→ перевірка дубліката
→ preview (status=previewed)
→ рішення адміністратора
→ approved
→ створення draft Material і status=imported
```

Адміністратор може відхилити запис (`rejected`), не створюючи `Material`.
Некоректний або недоступний запис отримує `failed` із безпечним описом
помилки в `error_message`. Це поле не може містити credentials, tokens,
passwords, secrets або повний production stack trace. `last_fetched_at`
оновлюється лише після успішної перевірки або отримання feed.

## Рекомендації

Окрема складна модель рекомендацій у MVP не створюється. Дані для
персоналізованої стрічки надходять із:

- `ViewHistory`;
- `Material.tags`;
- `Material.category`;
- `Material.view_count`;
- `Material.published_at`.

`RecommendationService` ізольований у application `recommendations` і
використовує простий прозорий алгоритм:

```text
score = tag_score + category_score + popularity_score + freshness_score
```

Кожен компонент має детерміновану нормалізацію та окреме unit test coverage.
Machine Learning не використовується у v1.

## Поведінка видалення ForeignKey

| Зв'язок | Політика | Обґрунтування |
|---|---|---|
| `Material.author` | `SET_NULL` | Зберегти опублікований матеріал і показати «Автор видалений» |
| `Comment.user` | `SET_NULL` | Зберегти коментар і модераційний аудит |
| `Material.category` | `SET_NULL` | Видалення категорії не видаляє матеріал |
| `Ban.user` | `SET_NULL` | Зберегти історію блокувань після видалення користувача |
| `Ban.created_by` | `SET_NULL` | Зберегти бан після видалення адміністратора |
| `Ban.revoked_by` | `SET_NULL` | Зберегти факт скасування без обов'язкового акаунта |
| `Ban.violation` | `SET_NULL` | Бан не повинен залежати від видалення зв'язку з violation |
| `Violation.user` | `SET_NULL` | Зберегти факт порушення після видалення користувача |
| `Violation.comment` | `PROTECT` | Зберегти причину та об'єкт порушення |
| `Violation.reviewed_by` | `SET_NULL` | Не руйнувати історію розгляду |
| `ModerationResult.comment` | `PROTECT` | Не втрачати результат перевірки коментаря |
| `ModerationResultRule.moderation_result` | `CASCADE` | Проміжний запис не має окремого життєвого циклу |
| `ModerationResultRule.moderation_rule` | `PROTECT` | Зберегти правило, використане в історичному результаті |
| `ModerationRule.sanction_policy` | `PROTECT` | Не видаляти політику, на яку посилається правило |
| `ModerationAction.user` | `SET_NULL` | Зберегти аудит дії |
| `ModerationAction.created_by` | `SET_NULL` | Зберегти дію після видалення адміністратора |
| `ModerationAction.comment` | `SET_NULL` | Дія зберігається незалежно від доступності коментаря |
| `ModerationAction.violation` | `SET_NULL` | Зберегти сам факт адміністративного рішення |
| `ModerationAction.moderation_rule` | `PROTECT` | Не дозволити видалити правило, використане в аудиті дій |
| `SiteSettings.updated_by` | `SET_NULL` | Глобальні налаштування не залежать від акаунта |
| `SiteRule.created_by` | `SET_NULL` | Зберегти правила після видалення адміністратора |
| `ExternalSource → ImportedMaterial` | `PROTECT` | Зберегти provenance імпортованого запису |
| `ImportedMaterial.material` | `SET_NULL` | Зберегти provenance після зміни локального матеріалу |

Для персональних похідних даних `SavedMaterial` і `ViewHistory` допускається
`CASCADE`, оскільки вони не є аудитом і не повинні залишати непотрібні
користувацькі записи після видалення акаунта.

## Database constraints та індекси

- `Material.slug` — `UniqueConstraint` або `unique=True`, індекс для URL і
  пошуку за slug.
- `SavedMaterial(user, material)` — складений `UniqueConstraint`.
- `Ban(user)` за умови `status="active"` — conditional
  `UniqueConstraint` `unique_active_ban_per_user`.
- `SiteRule.singleton_key` — `unique=True` і
  `CheckConstraint(singleton_key="default")`.
- `SiteSettings.singleton_key` — `unique=True` і
  `CheckConstraint(singleton_key="default")`.
- `ModerationResultRule(moderation_result, moderation_rule)` — складений
  `UniqueConstraint`.
- `ModerationAction.idempotency_key` — `unique=True`, `null=False`.
- `ImportedMaterial(external_source, external_id)` — складений унікальний
  constraint для наданого `external_id`; для записів без нього
  `ImportedMaterial(external_source, url)` захищає canonical URL від дублювання.
- `Material.view_count` — невід'ємне значення через `CheckConstraint`.
- `SiteRule`, `SiteSettings`, `Ban`, `ModerationResultRule` і
  `ImportedMaterial` мають індекси на полях, які використовуються для
  singleton lookup, статусних черг, deduplication та audit queries.

## Переходи станів

- `Comment`: `pending -> published|hidden|rejected`; `published -> hidden|deleted`;
  `hidden -> published|deleted`; `rejected -> published` лише вручну; будь-який
  стан може перейти в `deleted` дозволеною адміністративною дією.
- `Ban`: `active -> expired` після `ends_at` або `active -> revoked` вручну.
  Під час `revoked` заповнюються `revoked_at` і `revoked_by`.
- `SiteRule`: редагування оновлює єдиний активний текст.
- `SiteSettings`: редагування оновлює єдиний глобальний запис.
- `ImportedMaterial`: `fetched -> previewed -> approved|rejected`;
  `approved -> imported`; помилка отримання або обробки дає `failed`.

## Інваріанти та гарантії

- `Material.slug` унікальний і стабільно генерується з назви з числовим
  суфіксом при конфлікті.
- `Material.author`, `Comment.user` і `Ban.user` nullable та не використовують
  `CASCADE`; після видалення користувача показується нейтральне значення.
- Видалення `Category` не видаляє `Material`.
- Для одного користувача одночасно існує не більше одного `Ban` зі статусом
  `active`; це забезпечується conditional unique constraint PostgreSQL і
  транзакційним сервісом.
- Історичні `expired` і `revoked` записи `Ban` зберігаються.
- Повторний аналіз не створює дубліката `Violation` або `ModerationAction`.
- Спрацьовані правила зберігаються через `ModerationResultRule`, а не списком
  ідентифікаторів.
- Ручна дія має пріоритет через `moderation_locked`.
- `SiteRule` і `ModerationRule` мають різні призначення і не дублюють одна одну.
- `SiteRule` має `singleton_key="default"`, `unique=True` і
  `CheckConstraint`; сервіс створює або оновлює лише цей запис.
- `SiteSettings` має `singleton_key="default"`, `unique=True` і
  `CheckConstraint`; сервіс створює або оновлює лише цей запис.
- `ImportedMaterial` не імпортується повторно для тієї самої пари джерело /
  зовнішній ідентифікатор або canonical URL.
- `ModerationRule`, використане в `ModerationResultRule` або
  `ModerationAction`, не видаляється фізично; для нього встановлюється
  `is_active=False`.
- `ModerationAction.idempotency_key` є обов'язковим і глобально унікальним.
- `RecommendationService` використовує лише визначені джерела та прозоре
  score-правило без Machine Learning у v1.
