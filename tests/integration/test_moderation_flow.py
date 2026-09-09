import pytest
from tests.factories import user,material
from apps.comments.services import create_comment
from apps.moderation.models import ModerationRule,SanctionPolicy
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
