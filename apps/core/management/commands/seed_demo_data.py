from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.text import slugify

from apps.materials.models import Category, Material, Tag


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
            ("У центрі міста відкрили новий громадський простір", "Місто отримало місце для зустрічей, подій і відпочинку мешканців.", "news"),
            ("Як зміниться рух транспорту цього тижня", "Розповідаємо про тимчасові зміни маршрутів і важливі обмеження для водіїв.", "news"),
            ("П’ять ідей для активного вихідного у нашій громаді", "Добірка місцевих локацій та подій, які варто відвідати цієї суботи.", "article"),
        ]
        for title, excerpt, material_type in items:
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
            if created:
                material.tags.set(tags[:2])
        self.stdout.write(self.style.SUCCESS("Demo news are ready."))
