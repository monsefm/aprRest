from django.contrib import admin
from django.urls import path, include, re_path
from django.conf.urls import include, url
from rest_framework import routers
from rest_framework_simplejwt.views import (TokenObtainPairView,TokenRefreshView, TokenVerifyView)
from control import views
from control.urls import router as router_control
from ssr.urls import router as router_ssr
from infraestructura.urls import router as router_infraestructura
from log.views import Historial_CambiosViewSet
from django.contrib.staticfiles.urls import staticfiles_urlpatterns
from django.conf.urls.static import static
from apr.settings import MEDIA_URL, MEDIA_ROOT
from django.conf import settings


class DefaultRouter(routers.DefaultRouter):
   
    def extend(self, router):       
        self.registry.extend(router.registry)


router = DefaultRouter()
router.extend(router_control)
router.extend(router_ssr)
router.extend(router_infraestructura)
#router.extend(router_log)

urlpatterns = [
    # Routes viewsets of the all apis
    path('api/', include(router.urls)),
    url('api/', include('ssr.urls')),
    url('api/', include('infraestructura.urls')),
    url('api/', include('control.urls')),
    path('api/historial/', Historial_CambiosViewSet.as_view(), name='historial_cambios'),
    path('api/admin/', admin.site.urls),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
    path('api/token/verify/', TokenVerifyView.as_view(), name='token_verify'),
    path('api/login/', views.LoginViewSet.as_view(), name="api_login"),
    path('api/logout/', views.LogoutAPIView.as_view(), name="api_logout"),
    
]

urlpatterns += staticfiles_urlpatterns()
urlpatterns += static(MEDIA_URL, document_root=MEDIA_ROOT)
