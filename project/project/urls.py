from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.templatetags.static import static as static_url
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('main.urls')),
    path('users/', include('users.urls')),
    # браузеры сами запрашивают /favicon.ico (например, на страницах админки)
    path('favicon.ico', RedirectView.as_view(url=static_url('favicon.svg'), permanent=True)),
]

# В режиме разработки Django сам отдаёт загруженные файлы (фото постов, аватары).
# На боевом сервере этим занимается nginx.
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
