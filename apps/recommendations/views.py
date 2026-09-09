from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .services import RecommendationService
@login_required
def feed(request): return render(request,"recommendations/feed.html",{"materials":RecommendationService.for_user(request.user)})
