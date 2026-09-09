from django.contrib import admin
from .models import Material,Category,Tag
@admin.register(Material)
class MaterialAdmin(admin.ModelAdmin): list_display=("title","status","material_type","published_at","view_count"); list_filter=("status","material_type"); prepopulated_fields={"slug":("title",)}
admin.site.register(Category); admin.site.register(Tag)
