from django.db import transaction
from .models import SiteSettings
@transaction.atomic
def get_settings(): return SiteSettings.objects.get_or_create(singleton_key="default")[0]
def update_settings(user,**values):
 obj=get_settings(); [setattr(obj,k,v) for k,v in values.items() if k in {"background_color","text_color","accent_color","primary_color","font_family","base_font_size"}]; obj.updated_by=user; obj.full_clean(); obj.save(); return obj
