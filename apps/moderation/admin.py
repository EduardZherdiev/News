from django.contrib import admin
from .models import SiteRule,SanctionPolicy,ModerationRule,ModerationResult,ModerationResultRule,Violation,ModerationAction,Ban,MaterialBan
for model in [SiteRule,SanctionPolicy,ModerationRule,ModerationResult,ModerationResultRule,Violation,ModerationAction,Ban,MaterialBan]: admin.site.register(model)
