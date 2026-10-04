import pytest
from django.test import Client
from django.urls import reverse
from tests.factories import user,material
from apps.comments.services import create_comment
from apps.moderation.models import ModerationRule,SanctionPolicy
from apps.moderation.models import MaterialBan
@pytest.mark.django_db
def test_clean_comment_published():
 c=create_comment(user=user(),material=material(),body="Дякую за новину")
 assert c.status=="published"
@pytest.mark.django_db
def test_prohibited_word_hidden():
 u=user(username="moderator-user"); m=material(slug="moderated")
 p=SanctionPolicy.objects.create(name="hide",severity="medium",action_type="hide_comment")
 ModerationRule.objects.create(name="word",rule_type="prohibited_word",pattern="погроза",severity="medium",sanction_policy=p)
 c=create_comment(user=u,material=m,body="Це погроза")
 assert c.status in {"hidden","rejected"}
@pytest.mark.django_db
def test_repeated_symbols_are_hidden_automatically():
 c=create_comment(user=user(username="symbols-user"),material=material(slug="symbols"),body="Це дуже важливо!!!!")
 assert c.status=="hidden"
@pytest.mark.django_db
def test_duplicate_comments_are_hidden_automatically():
 u=user(username="duplicate-user"); m=material(slug="duplicates")
 first=create_comment(user=u,material=m,body="Однакова думка")
 second=create_comment(user=u,material=m,body="Однакова думка")
 assert first.status=="published" and second.status=="hidden"
@pytest.mark.django_db
def test_published_material_with_repeated_symbols_is_archived():
 m=material(slug="blocked-material",status="draft",body="Текст із символами !!!!!")
 m.status="published"; m.save()
 m.refresh_from_db()
 assert m.status=="archived"
 assert MaterialBan.objects.filter(material=m,status="active",source="automatic").exists()
@pytest.mark.django_db
def test_only_author_or_administrator_can_delete_material():
 author=user(username="material-author",is_staff=True); outsider=user(username="material-outsider",is_staff=True); m=material(slug="deletable-material",author=author); comment=create_comment(user=author,material=m,body="Коментар для видалення")
 client=Client(); client.force_login(outsider)
 response=client.post(reverse("materials:editorial-delete",args=[m.id])); assert response.status_code==403
 client.force_login(author); response=client.post(reverse("materials:editorial-delete",args=[m.id]))
 m.refresh_from_db(); assert response.status_code==302 and m.status=="deleted"
 response=client.post(reverse("materials:editorial-permanent-delete",args=[m.id]))
 assert response.status_code==302 and not type(m).objects.filter(pk=m.pk).exists() and not type(comment).objects.filter(pk=comment.pk).exists()
@pytest.mark.django_db
def test_moderation_queue_has_separate_tabs():
 admin=user(username="queue-admin",is_staff=True,is_superuser=True)
 client=Client(); client.force_login(admin)
 response=client.get(reverse("dashboard:moderation"),{"tab":"comments"})
 assert response.status_code==200 and b"data-moderation-tab=\"materials\"" in response.content and b"data-moderation-tab=\"comments\"" in response.content
