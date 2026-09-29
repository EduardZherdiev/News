from datetime import timedelta
from django.db import transaction
from django.utils import timezone
from .models import SiteRule,SanctionPolicy,ModerationRule,ModerationResult,ModerationResultRule,Violation,ModerationAction,Ban,MaterialBan
from .rules import DEFAULT_PROHIBITED_WORDS,normalize_text,normalized_hash,matches
DEFAULT_SITE_RULE_BODY = """Наші правила потрібні, щоб міський портал залишався безпечним і корисним.

1. Повага до людей
Заборонені образи, приниження за будь-якою ознакою, цькування та погрози.
Приклади: «ти дурень», «таких людей треба вигнати», побажання фізичної розправи.
Пряма погроза насильством або переслідування — підстава для негайного постійного бану.

2. Нецензурна лексика та мова ненависті
Не публікуйте вульгарні образи, дискримінаційні вислови чи заклики до насильства
проти груп людей. Навіть заміна окремих літер символами не змінює порушення.
Повторне використання образ після попередження — тимчасовий бан на 7 днів.

3. Спам і реклама
Заборонені масові однакові коментарі, реклама без дозволу, шахрайські посилання,
прохання переказати гроші та навмисне перенаправлення на небезпечні сайти.
Одноразовий рекламний коментар — приховування і попередження; повторення — бан на 1 день.

4. Флуд і повторювані символи
Не надсилайте десятки коротких повідомлень поспіль або текст на кшталт
«аааааааааааааааааааааа» чи «!!!!!!!!!!!!!!». Перший випадок — обмеження на 1 годину,
повторний — бан на 1 день.

5. Дублікати та обхід блокування
Не дублюйте той самий коментар і не створюйте нові акаунти для обходу санкцій.
Повторний обхід активного бану — бан на 30 днів, систематичні спроби — постійний бан.

Типи санкцій
Попередження — порушення зафіксовано, але доступ зберігається.
Приховування коментаря — коментар бачить лише автор і модератори.
Відхилення — коментар не публікується через серйозне порушення.
Тимчасовий бан — заборона коментувати та виконувати активні дії на визначений строк.
Постійний бан — повне блокування активних дій за погрози, мову ненависті,
шахрайство або систематичний обхід санкцій.

Модерація враховує контекст, історію порушень і може передати неоднозначний випадок
адміністратору. Не публікуйте персональні дані, паролі чи приватну інформацію інших людей."""
def get_site_rule():
 rule,_=SiteRule.objects.get_or_create(singleton_key="default",defaults={"title":"Правила сайту","body":DEFAULT_SITE_RULE_BODY}); return rule
def update_site_rule(body,title="Правила сайту",user=None):
 with transaction.atomic():
  r=get_site_rule(); r.body=body.strip(); r.title=title.strip() or "Правила сайту"; r.created_by=user; r.published_at=timezone.now(); r.save(); return r
def ensure_default_moderation_rules():
 policies={}
 for severity,action,name in [("medium","hide_comment","Автоматично: приховати типові порушення"),("high","reject_comment","Автоматично: відхилити небезпечний вміст")]:
  policies[severity]=SanctionPolicy.objects.get_or_create(name=name,defaults={"severity":severity,"threshold":1,"action_type":action,"decision_mode":"automatic"})[0]
 for word in DEFAULT_PROHIBITED_WORDS:
  rule,_=ModerationRule.objects.get_or_create(name=f"Автоматично: заборонене слово — {word}",defaults={"rule_type":"prohibited_word","pattern":word,"severity":"high","priority":10,"description":f"Заборонене слово або вислів: «{word}».","sanction_policy":policies["high"]})
  if rule.sanction_policy_id is None: rule.sanction_policy=policies["high"]; rule.save(update_fields=["sanction_policy","updated_at"])
 defaults=[("Автоматично: повторювані символи","repeated_character","medium","Три або більше однакових символів поспіль."),("Автоматично: повторний коментар","duplicate","medium","Повторення вже опублікованого коментаря."),("Автоматично: часті коментарі","rate_limit","medium","Три коментарі одного користувача за короткий проміжок часу.")]
 for name,rule_type,severity,description in defaults:
  rule,_=ModerationRule.objects.get_or_create(name=name,defaults={"rule_type":rule_type,"severity":severity,"priority":20,"description":description,"sanction_policy":policies[severity]})
  if rule.sanction_policy_id is None: rule.sanction_policy=policies[severity]; rule.save(update_fields=["sanction_policy","updated_at"])
 return ModerationRule.objects.filter(is_active=True)
class SanctionPolicyService:
 @staticmethod
 def policy_for(severity): return SanctionPolicy.objects.filter(severity=severity,is_active=True).order_by("threshold").first()
 @staticmethod
 def duration_for(policy,user):
  if policy and policy.duration: return policy.duration
  if policy and policy.severity=="high":
   count=Violation.objects.filter(user=user,severity="high").count()
   return timedelta(days=1 if count<=1 else 7 if count==2 else 30)
  return None
 @classmethod
 def apply(cls,comment,violation,rule=None):
  policy=(rule.sanction_policy if rule else None) or cls.policy_for(violation.severity)
  if not policy or policy.decision_mode=="manual_review": return None
  duration=cls.duration_for(policy,comment.user); action=policy.action_type
  if action=="hide_comment": comment.status="hidden"
  elif action=="reject_comment": comment.status="rejected"
  comment.save(update_fields=["status"])
  key=f"auto:{comment.pk}:{violation.pk}:{action}"
  obj,_=ModerationAction.objects.get_or_create(idempotency_key=key,defaults={"user":comment.user,"comment":comment,"violation":violation,"moderation_rule":rule,"action_type":action,"source":"automatic","reason":violation.description,"duration":duration})
  if action in ("temporary_ban","permanent_ban") and comment.user:
   ends=None if action=="permanent_ban" else timezone.now()+duration
   create_ban(user=comment.user,reason=violation.description,source="automatic",ends_at=ends,violation=violation)
  return obj
def create_ban(*,user,reason,source="administrator",ends_at=None,violation=None,created_by=None):
 now=timezone.now()
 try:
  with transaction.atomic(): return Ban.objects.create(user=user,reason=reason,source=source,started_at=now,ends_at=ends_at,status="active",violation=violation,created_by=created_by)
 except Exception:
  return Ban.objects.filter(user=user,status="active").first()
def revoke_ban(ban,by=None): ban.status="revoked"; ban.revoked_at=timezone.now(); ban.revoked_by=by; ban.save(update_fields=["status","revoked_at","revoked_by"]); return ban
def ban_material(material,reason,by=None,source="administrator"):
 reason=(reason or "").strip() or "Матеріал заблоковано адміністратором."
 with transaction.atomic():
  active=MaterialBan.objects.filter(material=material,status="active").first()
  if active: return active
  ban=MaterialBan.objects.create(material=material,reason=reason,source=source,previous_status=material.status,created_by=by)
  material.status="archived"; material.save(update_fields=["status","updated_at"])
  return ban
def restore_material(material,by=None):
 with transaction.atomic():
  ban=MaterialBan.objects.filter(material=material,status="active").order_by("-started_at").first()
  if not ban: return material
  ban.status="revoked"; ban.revoked_at=timezone.now(); ban.revoked_by=by; ban.save(update_fields=["status","revoked_at","revoked_by"])
  material.status=ban.previous_status if ban.previous_status in dict(material.STATUSES) else "published"; material._skip_auto_moderation=True; material.save(update_fields=["status","updated_at"])
  return material
def moderate_comment(comment):
 text=normalize_text(comment.body); rules=list(ensure_default_moderation_rules().order_by("priority","pk")); matched=[r for r in rules if matches(r,comment.body,comment)]
 severity=max((r.severity for r in matched),key={"low":1,"medium":2,"high":3,"critical":4}.get,default=None)
 decision="published" if not matched else "rejected" if severity in ("high","critical") else "hidden"
 result=ModerationResult.objects.create(comment=comment,decision=decision,normalized_hash=normalized_hash(comment.body),severity=severity,source="automatic")
 for rule in matched:
  ModerationResultRule.objects.create(moderation_result=result,moderation_rule=rule,match_details={"pattern":rule.pattern})
  violation,_=Violation.objects.get_or_create(comment=comment,violation_type=rule.rule_type,source="automatic",defaults={"user":comment.user,"description":rule.description or f"Спрацювало правило: {rule.name}","severity":rule.severity})
  SanctionPolicyService.apply(comment,violation,rule)
 comment.status=decision; comment.save(update_fields=["status"]); return comment
def moderate_material(material):
 text="\n".join((material.title,material.excerpt,material.body)); rules=list(ensure_default_moderation_rules().order_by("priority","pk")); matched=[r for r in rules if r.rule_type in {"prohibited_word","regex","repeated_character"} and matches(r,text)]
 if not matched: return None
 reasons=" ".join(dict.fromkeys(r.description or r.name for r in matched))
 return ban_material(material,f"Автоматичне блокування: {reasons}",source="automatic")
class ModerationService:
 def moderate(self,comment):
  if comment.moderation_locked: return comment
  return moderate_comment(comment)
 @staticmethod
 def manual_decision(comment,decision,user,reason=""):
  comment.status=decision; comment.moderation_locked=True
  if decision=="published": comment.deleted_at=None
  comment.save(update_fields=["status","moderation_locked","deleted_at"])
  return ModerationAction.objects.create(user=comment.user,comment=comment,action_type="restore_comment" if decision=="published" else "hide_comment",source="administrator",reason=reason,created_by=user,idempotency_key=f"manual:{comment.pk}:{timezone.now().timestamp()}")
