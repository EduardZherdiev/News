from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.text import slugify
from django.contrib.auth import get_user_model
from django.core.files import File
from pathlib import Path

from apps.materials.models import Category, Material, Tag
from apps.moderation.services import DEFAULT_SITE_RULE_BODY
from apps.moderation.models import SiteRule


class Command(BaseCommand):
    help = "Create a small set of published demo news for local development."

    def handle(self, *args, **options):
        category, _ = Category.objects.get_or_create(
            slug="city", defaults={"name": "Місто", "description": "Новини громади"}
        )
        tag_names = ["Громада", "Події", "Розвиток"]
        tags = [
            Tag.objects.get_or_create(name=name, defaults={"slug": name.lower()})[0]
            for name in tag_names
        ]
        items = [
            ("У центрі міста відкрили новий громадський простір", "Місто отримало місце для зустрічей, подій і відпочинку мешканців.", "news", "News.jpg"),
            ("Як зміниться рух транспорту цього тижня", "Розповідаємо про тимчасові зміни маршрутів і важливі обмеження для водіїв.", "news", "news-1.jpg"),
            ("П’ять ідей для активного вихідного у нашій громаді", "Добірка місцевих локацій та подій, які варто відвідати цієї суботи.", "article", "news-3.jpg"),
        ]
        for title, excerpt, material_type, image_name in items:
            material, created = Material.objects.get_or_create(
                title=title,
                defaults={
                    "slug": slugify(title, allow_unicode=True),
                    "excerpt": excerpt,
                    "body": f"{excerpt}\n\nСлідкуйте за оновленнями міського порталу новин.",
                    "material_type": material_type,
                    "category": category,
                    "status": "published",
                    "published_at": timezone.now(),
                },
            )
            if not material.image:
                image_path = Path("static/images") / image_name
                if image_path.exists():
                    with image_path.open("rb") as image_file:
                        material.image.save(image_name, File(image_file), save=True)
            if created:
                material.tags.set(tags[:2])
        User = get_user_model()
        credentials = [
            ("admin", "AdminNews2026!", True, True),
            ("editor", "EditorNews2026!", True, False),
            ("reader", "ReaderNews2026!", False, False),
        ]
        for username, password, is_staff, is_superuser in credentials:
            user, created = User.objects.get_or_create(username=username, defaults={"email": f"{username}@example.local"})
            user.is_staff = is_staff
            user.is_superuser = is_superuser
            user.set_password(password)
            user.save()
        rule, _ = SiteRule.objects.get_or_create(singleton_key="default")
        if len(rule.body) < 300:
            rule.body = DEFAULT_SITE_RULE_BODY
            rule.save(update_fields=["body"])
        self.stdout.write(self.style.SUCCESS("Demo news are ready."))
