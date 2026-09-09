from django.contrib import admin
from .models import SiteRule,SanctionPolicy,ModerationRule,ModerationResult,ModerationResultRule,Violation,ModerationAction,Ban
for model in [SiteRule,SanctionPolicy,ModerationRule,ModerationResult,ModerationResultRule,Violation,ModerationAction,Ban]: admin.site.register(model)
