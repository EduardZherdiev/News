from rest_framework import serializers
from ..models import SavedMaterial
class SavedMaterialSerializer(serializers.ModelSerializer):
 class Meta: model=SavedMaterial; fields=["id","material","created_at"]
