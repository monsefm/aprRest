from django.urls import path, include
from django.conf.urls import url
from rest_framework import routers
from control import views
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.conf.urls.static import static
from apr.settings import MEDIA_URL, MEDIA_ROOT

router = routers.SimpleRouter()
router.register(r'users', views.UsuarioViewSet)

urlpatterns = [
	path('', include(router.urls)),
    url(r'^getSelects/$', views.get_selects)
	
]

#urlpatterns += staticfiles_urlpatterns()
#urlpatterns += static(MEDIA_URL, document_root=MEDIA_ROOT)
