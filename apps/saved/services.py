from .models import SavedMaterial
def save_material_for_user(user,material): return SavedMaterial.objects.get_or_create(user=user,material=material)
def remove_saved(user,material): SavedMaterial.objects.filter(user=user,material=material).delete()
