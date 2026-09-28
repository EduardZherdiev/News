from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .services import RecommendationService
from .services import ViewHistoryService
@login_required
def feed(request): return render(request,"recommendations/feed.html",{"materials":RecommendationService.for_user(request.user)})
@login_required
def history(request):
 tag_stats=ViewHistoryService.tag_statistics(request.user)
 return render(request,"recommendations/history.html",{"tag_stats":tag_stats,"total_views":sum(tag["view_count"] for tag in tag_stats)})
