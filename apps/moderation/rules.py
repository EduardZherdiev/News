import hashlib
import re
import unicodedata
from django.utils import timezone
DEFAULT_PROHIBITED_WORDS=("дурень","дурепа","ідіот","дебіл","кретин","мразь","мерзота","скотина","тварюка","покидьок","сука","блядь","бляха","йди нахуй","пішов нахуй")
def normalized_for_match(value): return unicodedata.normalize("NFKC",value or "").lower()
def normalize_text(value):
 value=re.sub(r"(.)\1{2,}",r"\1\1",normalized_for_match(value)); return re.sub(r"\s+"," ",value).strip()
def normalized_hash(value): return hashlib.sha256(normalize_text(value).encode()).hexdigest()
def matches(rule,text,comment=None):
 value=normalized_for_match(text); p=normalize_text(rule.pattern)
 if rule.rule_type=="prohibited_word": return bool(p and re.search(r"(?<!\w)"+re.escape(p)+r"(?!\w)",value))
 if rule.rule_type=="regex":
  try: return bool(re.search(rule.pattern,value,re.I))
  except re.error: return False
 if rule.rule_type=="repeated_character": return bool(re.search(r"(.)\1{2,}",value))
 if rule.rule_type=="duplicate" and comment:
  candidate=normalize_text(text)
  return any(normalize_text(item.body)==candidate for item in comment.__class__.objects.filter(user=comment.user,material=comment.material).exclude(pk=comment.pk).only("body"))
 if rule.rule_type=="rate_limit" and comment and comment.user:
  from datetime import timedelta
  return comment.__class__.objects.filter(user=comment.user,created_at__gte=timezone.now()-timedelta(minutes=5)).exclude(pk=comment.pk).count()>=2
 return False
