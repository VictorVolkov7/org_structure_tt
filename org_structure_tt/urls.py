from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import path, include


urlpatterns = [
    path('admin/', admin.site.urls),
] + static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)


if settings.DEBUG and settings.USE_DEBUG_TOOLBAR:
    try:
        import debug_toolbar  # noqa
        urlpatterns.append(path('__debug__/', include(debug_toolbar.urls)))
    except ModuleNotFoundError:
        pass
