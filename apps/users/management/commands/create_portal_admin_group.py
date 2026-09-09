from django.core.management.base import BaseCommand
from django.contrib.auth.models import Group, Permission
class Command(BaseCommand):
    help="Create Portal Administrators group"
    def handle(self,*args,**options):
        group,_=Group.objects.get_or_create(name="Portal Administrators")
        group.permissions.set(Permission.objects.filter(content_type__app_label__in=["materials","comments","moderation","settings_app","importers"]))
        self.stdout.write(self.style.SUCCESS("Portal Administrators ready"))
