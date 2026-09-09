import hashlib
import re
import unicodedata
from django.utils import timezone
def normalize_text(value):
 value=unicodedata.normalize("NFKC",value or "").lower(); value=re.sub(r"(.)\1{2,}",r"\1\1",value); return re.sub(r"\s+"," ",value).strip()
def normalized_hash(value): return hashlib.sha256(normalize_text(value).encode()).hexdigest()
def matches(rule,text,comment=None):
 value=normalize_text(text); p=normalize_text(rule.pattern)
 if rule.rule_type=="prohibited_word": return bool(p and re.search(r"(?<!\w)"+re.escape(p)+r"(?!\w)",value))
 if rule.rule_type=="regex":
  try: return bool(re.search(rule.pattern,value,re.I))
  except re.error: return False
 if rule.rule_type=="repeated_character": return bool(re.search(r"(.)\1{3,}",value))
 if rule.rule_type=="duplicate" and comment: return comment.__class__.objects.filter(user=comment.user,material=comment.material).exclude(pk=comment.pk).filter(body__iexact=text.strip()).exists()
 if rule.rule_type=="rate_limit" and comment and comment.user:
  from datetime import timedelta
  return comment.__class__.objects.filter(user=comment.user,created_at__gte=timezone.now()-timedelta(minutes=5)).exclude(pk=comment.pk).count()>=3
 return False
