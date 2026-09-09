from .services import get_settings
def theme(request): return {"site_settings":get_settings()}
