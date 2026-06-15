#from django.contrib import admin
from django.urls import path, include
from django.conf.urls import url

from rest_framework import routers
from ssr import views
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.conf.urls.static import static
from apr.settings import MEDIA_URL, MEDIA_ROOT


router = routers.SimpleRouter()
router.register(r'identificacion', views.IdentificacionViewSet)
router.register(r'localizacion', views.LocalizacionViewSet)
router.register(r'administracion', views.AdministracionViewSet)
router.register(r'pobatendida', views.Poblacion_atendidaViewSet)
router.register(r'deragua', views.Derechos_aguaViewSet)
router.register(r'proyecto', views.ProyectoViewSet)
router.register(r'inversion', views.Iniciativas_inversionViewSet)



urlpatterns = [
    url(r'^newSSR/$', views.getNewSSR),
    url(r'^statusRegs/$', views.status_regs),
    url(r'^listRegs/$', views.getListRegs),
    url(r'^saveGeomKML/$', views.saveGeomKML),
    url(r'^saveGeomZIP/$', views.saveGeomZIP),
    url(r'^newIDS/$', views.getNewIDs),
    url(r'^statusTables/$', views.getStatusTables),
    url(r'^updateInvData/$', views.updateDatoHeredadoInv),
    url(r'^saveGeomGPX/$', views.saveGeomGPX)

]

#urlpatterns += staticfiles_urlpatterns()
#urlpatterns += static(MEDIA_URL, document_root=MEDIA_ROOT)


