from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.text import slugify
from django.contrib.auth import get_user_model

from apps.materials.models import Category, Material, Tag
from apps.moderation.services import DEFAULT_SITE_RULE_BODY
from apps.moderation.models import SiteRule


class Command(BaseCommand):
    help = "Create a small set of published demo news for local development."

    def handle(self, *args, **options):
        categories = {
            slug: Category.objects.get_or_create(slug=slug, defaults={"name": name, "description": description})[0]
            for slug, name, description in [
                ("sport", "Спорт", "Спортивні події та активний спосіб життя."),
                ("lifestyle", "Стиль життя", "Здоров'я, культура, дозвілля та повсякденні звички."),
                ("news", "Новини", "Головні події міста та громади."),
            ]
        }
        tag_names = ["Громада", "Події", "Розвиток"]
        tags = [
            Tag.objects.get_or_create(name=name, defaults={"slug": name.lower()})[0]
            for name in tag_names
        ]
        items = [
            ("Міська команда готується до нового сезону", "Тренери та спортсмени розповіли про підготовку до важливих стартів.", "article", "sport"),
            ("Відкритий турнір з вуличного баскетболу", "На міському майданчику зустрінуться команди різного віку.", "news", "sport"),
            ("Як безпечно почати бігати навесні", "Практичні поради для тих, хто хоче додати більше руху у свій день.", "article", "sport"),
            ("Юні плавці привезли нагороди з обласних змагань", "Команда дитячої спортивної школи здобула призові місця.", "news", "sport"),
            ("Маршрут вихідного дня для велосипедистів", "Добірка безпечних доріг і мальовничих зупинок неподалік міста.", "article", "sport"),
            ("Ранкова зарядка просто неба", "У парку стартують безкоштовні тренування для мешканців громади.", "news", "sport"),
            ("Спорт об'єднує сусідів", "Історія дворової ліги, яка перетворила змагання на добру традицію.", "article", "sport"),
            ("П’ять звичок для спокійнішого ранку", "Невеликі зміни, які допомагають почати день організовано.", "article", "lifestyle"),
            ("Місцеві майстри відкрили ярмарок виробів", "На вихідних можна буде придбати кераміку, текстиль і подарунки ручної роботи.", "news", "lifestyle"),
            ("Як облаштувати затишний робочий простір", "Поради щодо світла, порядку та зручної організації домашнього місця.", "article", "lifestyle"),
            ("Кіноклуб запрошує на вечір українського кіно", "Після показу відбудеться відкрите обговорення стрічки.", "news", "lifestyle"),
            ("Сезонні овочі: просте меню на тиждень", "Добірка доступних ідей для корисних домашніх страв.", "article", "lifestyle"),
            ("У бібліотеці запрацював клуб настільних ігор", "Щосуботи відвідувачі зможуть знайомитися з новими іграми.", "news", "lifestyle"),
            ("Містяни діляться ідеями для зеленого міста", "Громадська ініціатива збирає пропозиції щодо дворів і громадських просторів.", "article", "lifestyle"),
            ("У центрі міста відкрили новий громадський простір", "Місто отримало місце для зустрічей, подій і відпочинку мешканців.", "news", "news"),
            ("Як зміниться рух транспорту цього тижня", "Розповідаємо про тимчасові зміни маршрутів і важливі обмеження для водіїв.", "news", "news"),
            ("П’ять ідей для активного вихідного у нашій громаді", "Добірка місцевих локацій та подій, які варто відвідати цієї суботи.", "article", "news"),
            ("Оновлений парк відкриють для відвідувачів", "У зеленій зоні завершили облаштування освітлення та лавок.", "news", "news"),
            ("Громада обговорила план розвитку району", "Мешканці подали пропозиції щодо транспорту, безпеки та благоустрою.", "article", "news"),
            ("У місті стартує весняне прибирання", "Волонтери та комунальні служби долучаться до спільної акції.", "news", "news"),
            ("Новий простір для навчання відкрили в громаді", "Школярі та дорослі отримали доступ до сучасної освітньої зони.", "article", "news"),
        ]
        image_urls = [
            "https://images.unsplash.com/photo-1495020689067-958852a7765e?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1504711434969-e33886168f5c?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1477959858617-67f85cf4f1df?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1517245386807-bb43f82c33c4?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=1200&q=80",
            "https://images.unsplash.com/photo-1497366754035-f200968a6e72?auto=format&fit=crop&w=1200&q=80",
        ]
        for title, excerpt, material_type, category_slug in items:
            body = "\n\n".join([
                excerpt,
                "Мешканці громади отримають більше можливостей для участі, навчання та спільного відпочинку. Організатори вже підготували програму і запрошують долучатися.",
                "Подія або ініціатива розвиватиметься протягом найближчих тижнів. Деталі, розклад і практичні рекомендації публікуватимуться на міському порталі.",
                "Учасники зазначають, що такі проєкти допомагають знайомитися із сусідами, підтримувати місцеві ініціативи та робити щоденне життя громади зручнішим.",
                "Слідкуйте за оновленнями, перевіряйте актуальний час проведення та обирайте формат участі, який підходить саме вам."
            ])
            material, created = Material.objects.get_or_create(
                title=title,
                defaults={
                    "slug": slugify(title, allow_unicode=True),
                    "excerpt": excerpt,
                    "body": body,
                    "material_type": material_type,
                    "category": categories[category_slug],
                    "status": "published",
                    "published_at": timezone.now(),
                },
            )
            material.category = categories[category_slug]
            material.body = body
            material.excerpt = excerpt
            material.image_url = image_urls[material.pk % len(image_urls)]
            material.status = "published"
            material.published_at = material.published_at or timezone.now()
            material.save(update_fields=["category", "status", "published_at", "body", "excerpt", "image_url"])
            material.tags.set(tags[:2])
        User = get_user_model()
        credentials = [
            ("admin", "AdminNews2026!", True, True),
            ("editor", "EditorNews2026!", True, False),
            ("reader", "ReaderNews2026!", False, False),
        ]
        for username, password, is_staff, is_superuser in credentials:
            user, created = User.objects.get_or_create(username=username, defaults={"email": f"{username}@example.local"})
            if created:
                user.is_staff = is_staff
                user.is_superuser = is_superuser
                user.set_password(password)
                user.save(update_fields=["is_staff", "is_superuser", "password"])
        editor = User.objects.get(username="editor")
        Material.objects.filter(author__isnull=True).update(author=editor)
        rule, _ = SiteRule.objects.get_or_create(singleton_key="default")
        if len(rule.body) < 300:
            rule.body = DEFAULT_SITE_RULE_BODY
            rule.save(update_fields=["body"])
        self.stdout.write(self.style.SUCCESS("Demo news are ready."))
