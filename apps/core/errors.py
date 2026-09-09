from django.http import JsonResponse
def not_found(request, exception): return JsonResponse({"detail":"Ресурс не знайдено."}, status=404)
def permission_denied(request, exception): return JsonResponse({"detail":"Недостатньо прав для цієї дії."}, status=403)
