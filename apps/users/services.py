from django.utils import timezone
def active_ban_for(user):
    if not user or not user.is_authenticated: return None
    from apps.moderation.models import Ban
    ban=Ban.objects.filter(user=user, status="active").order_by("-started_at").first()
    if ban and ban.ends_at and ban.ends_at <= timezone.now():
        ban.status="expired"; ban.save(update_fields=["status"]); return None
    return ban
def is_user_banned(user): return active_ban_for(user) is not None
