from rest_framework import serializers
from ..models import SiteRule,ModerationRule,Violation
class SiteRuleSerializer(serializers.ModelSerializer):
 class Meta: model=SiteRule; fields=["title","body","published_at","updated_at"]
class ModerationRuleSerializer(serializers.ModelSerializer):
 class Meta: model=ModerationRule; fields="__all__"
class ViolationSerializer(serializers.ModelSerializer):
 class Meta: model=Violation; fields="__all__"
