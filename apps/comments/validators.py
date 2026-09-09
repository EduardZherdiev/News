from django.core.exceptions import ValidationError
def validate_comment_body(value):
 if not value or not value.strip(): raise ValidationError("Коментар не може бути порожнім.")
 if len(value.strip())>5000: raise ValidationError("Коментар надто довгий.")
 return value
