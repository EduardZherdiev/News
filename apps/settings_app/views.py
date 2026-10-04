from django.contrib.auth.decorators import user_passes_test
from django.shortcuts import redirect, render

from .forms import SiteSettingsForm
from .services import THEME_PRESETS, get_settings, update_settings


def staff_required(user):
    return user.is_authenticated and user.is_staff


@user_passes_test(staff_required)
def site_settings(request):
    settings_obj = get_settings()
    form = SiteSettingsForm(request.POST or None, instance=settings_obj)
    if request.method == "POST" and form.is_valid():
        update_settings(request.user, **form.cleaned_data)
        return redirect("settings_app:site-settings")
    return render(request, "settings_app/site_settings.html", {"form": form, "theme_presets": THEME_PRESETS})
