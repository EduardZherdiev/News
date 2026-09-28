from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.urls import reverse_lazy
from .forms import RegistrationForm,ProfileForm,PasswordChangeForm
from apps.moderation.models import Ban
from apps.recommendations.services import ViewHistoryService
class UserLoginView(LoginView): template_name="users/login.html"
class UserLogoutView(LogoutView): next_page=reverse_lazy("materials:home")
def register(request):
    form=RegistrationForm(request.POST or None)
    if form.is_valid(): user=form.save(); login(request,user); return redirect("core:health")
    return render(request,"users/register.html",{"form":form})
@login_required
def profile(request):
    return render(request,"users/profile.html",{"tag_stats":ViewHistoryService.tag_statistics(request.user)})

@login_required
def change_theme(request):
    if request.method=="POST":
        request.session["theme"]=request.POST.get("theme","light")
    next_url=request.POST.get("next") or request.META.get("HTTP_REFERER") or "materials:home"
    if url_has_allowed_host_and_scheme(next_url,allowed_hosts={request.get_host()},require_https=request.is_secure()):
        return redirect(next_url)
    return redirect("materials:home")

@login_required
def profile_edit(request):
    profile_form=ProfileForm(request.POST or None,instance=request.user,prefix="profile")
    password_form=PasswordChangeForm(request.user,request.POST or None,prefix="password")
    if request.method=="POST":
        action=request.POST.get("action")
        form={"profile":profile_form,"password":password_form}.get(action)
        if form is None:
            return redirect("users:profile-edit")
        if form.is_valid():
            form.save()
            if action=="password": update_session_auth_hash(request,request.user)
            return redirect("users:profile-edit")
    return render(request,"users/profile_edit.html",{"profile_form":profile_form,"password_form":password_form})

@login_required
def profile_comments(request):
    comments=request.user.comments.select_related("material").prefetch_related("violations","moderation_results","moderation_actions").order_by("-created_at")
    bans=Ban.objects.filter(user=request.user).select_related("violation").order_by("-started_at")
    return render(request,"users/profile_comments.html",{"comments":comments,"bans":bans})
