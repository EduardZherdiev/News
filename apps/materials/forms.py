from django import forms
from .models import Material
class MaterialForm(forms.ModelForm):
 def __init__(self,*args,**kwargs):
  super().__init__(*args,**kwargs)
  self.fields["image"].required=True
 class Meta: model=Material; fields=["material_type","title","excerpt","body","status","access_level","category","tags","image"]
 labels={"material_type":"Тип матеріалу","title":"Заголовок","excerpt":"Короткий опис","body":"Текст матеріалу","status":"Статус","access_level":"Доступ","category":"Тема","tags":"Теги","image":"Зображення"}
 help_texts={"excerpt":"Короткий вступ, який побачать у картці матеріалу.","body":"Розгорнутий текст новини або статті.","image":"Додайте зображення — без нього матеріал не можна опублікувати."}
 widgets={"excerpt":forms.Textarea(attrs={"rows":3,"placeholder":"Про що цей матеріал?"}),"body":forms.Textarea(attrs={"rows":14,"placeholder":"Напишіть повний текст матеріалу..."}),"title":forms.TextInput(attrs={"placeholder":"Введіть заголовок"}),"tags":forms.SelectMultiple(attrs={"class":"tag-select"})}
