from django import forms
from .models import Material
class MaterialForm(forms.ModelForm):
 def __init__(self,*args,**kwargs):
  super().__init__(*args,**kwargs)
  self.fields["image"].required=False
 def clean(self):
  cleaned_data=super().clean()
  if not cleaned_data.get("image") and not cleaned_data.get("image_url") and not self.instance.image:
   raise forms.ValidationError("Додайте файл зображення або посилання на нього.")
  return cleaned_data
 class Meta: model=Material; fields=["material_type","title","excerpt","body","status","access_level","category","tags","image","image_url"]
 labels={"material_type":"Тип матеріалу","title":"Заголовок","excerpt":"Короткий опис","body":"Текст матеріалу","status":"Статус","access_level":"Доступ","category":"Тема","tags":"Теги","image":"Локальне зображення","image_url":"Посилання на зображення"}
 help_texts={"excerpt":"Короткий вступ, який побачать у картці матеріалу.","body":"Розгорнутий текст новини або статті.","image":"Необов’язково, якщо вказано посилання.","image_url":"Пряме HTTPS-посилання на зображення з інтернету."}
 widgets={"excerpt":forms.Textarea(attrs={"rows":3,"placeholder":"Про що цей матеріал?"}),"body":forms.Textarea(attrs={"rows":14,"placeholder":"Напишіть повний текст матеріалу..."}),"title":forms.TextInput(attrs={"placeholder":"Введіть заголовок"}),"image_url":forms.URLInput(attrs={"placeholder":"https://images.unsplash.com/..."}),"tags":forms.SelectMultiple(attrs={"class":"tag-select"})}
