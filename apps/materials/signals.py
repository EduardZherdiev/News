from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Material


@receiver(post_save, sender=Material, dispatch_uid="materials.auto_moderate_published")
def auto_moderate_published_material(sender, instance, **kwargs):
    if instance.status != "published" or getattr(instance, "_skip_auto_moderation", False):
        return
    from apps.moderation.services import moderate_material

    moderate_material(instance)
