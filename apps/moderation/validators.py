from django.core.exceptions import ValidationError
def validate_site_rule_key(value):
 if value!="default": raise ValidationError("Допустимий лише ключ default.")
