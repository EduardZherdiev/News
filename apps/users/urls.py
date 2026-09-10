from django.urls import path
from .views import register, profile, profile_edit, profile_comments, change_theme, UserLoginView, UserLogoutView
app_name="users"
urlpatterns=[path("register/",register,name="register"),path("login/",UserLoginView.as_view(),name="login"),path("logout/",UserLogoutView.as_view(),name="logout"),path("profile/",profile,name="profile"),path("profile/edit/",profile_edit,name="profile-edit"),path("profile/comments/",profile_comments,name="profile-comments"),path("theme/",change_theme,name="change-theme")]
