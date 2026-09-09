from rest_framework import serializers
from ..models import Material,Category,Tag
class CategorySerializer(serializers.ModelSerializer):
 class Meta: model=Category; fields="__all__"
class TagSerializer(serializers.ModelSerializer):
 class Meta: model=Tag; fields="__all__"
class MaterialSerializer(serializers.ModelSerializer):
 category=CategorySerializer(read_only=True); tags=TagSerializer(many=True,read_only=True)
 class Meta: model=Material; fields=["id","material_type","title","slug","excerpt","body","published_at","status","access_level","image","view_count","category","tags"]
