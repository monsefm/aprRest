#from django.contrib import admin
from django.urls import path, include
from django.conf.urls import url

from rest_framework import routers
from infraestructura import views
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.conf.urls.static import static
from apr.settings import MEDIA_URL, MEDIA_ROOT


router = routers.SimpleRouter()
router.register(r'captacion', views.CaptacionViewSet)
router.register(r'almacenamiento', views.AlmacenamientoViewSet)
router.register(r'redes', views.RedesViewSet)
router.register(r'ptas', views.PtasViewSet)

urlpatterns = [
    url(r'^saveRedGeomKML/$', views.saveRedGeomKML),
    url(r'^saveRedGeomZIP/$', views.saveRedGeomZIP),
    url(r'^saveRedGeomGPX/$', views.saveRedGeomGPX)
]
