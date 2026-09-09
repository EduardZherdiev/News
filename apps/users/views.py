from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from .forms import RegistrationForm
from .services import active_ban_for
class UserLoginView(LoginView): template_name="users/login.html"
class UserLogoutView(LogoutView): next_page=reverse_lazy("core:health")
def register(request):
    form=RegistrationForm(request.POST or None)
    if form.is_valid(): user=form.save(); login(request,user); return redirect("core:health")
    return render(request,"users/register.html",{"form":form})
@login_required
def profile(request): return render(request,"users/profile.html",{"ban":active_ban_for(request.user)})
