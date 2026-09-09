from django.urls import path
from .views import SiteRuleAPI,ModerationRulesAPI,ViolationsAPI,ModerationCommentActionsAPI,ModerationStatisticsAPI
urlpatterns=[path("site-rules/",SiteRuleAPI.as_view()),path("admin/moderation/comments/",ModerationCommentActionsAPI.as_view()),path("admin/moderation/comments/<int:comment_id>/actions/",ModerationCommentActionsAPI.as_view()),path("admin/moderation/rules/",ModerationRulesAPI.as_view()),path("admin/moderation/violations/",ViolationsAPI.as_view()),path("admin/moderation/statistics/",ModerationStatisticsAPI.as_view())]
