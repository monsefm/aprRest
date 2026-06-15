from django.shortcuts import render
from log.models import *
from rest_framework import viewsets, filters, generics
from log.serializers import *
import django_filters.rest_framework
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.http import HttpResponse, JsonResponse

class Historial_CambiosViewSet(generics.ListAPIView):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,)
    queryset = Historial_Cambios.objects.all().order_by('-fecha')
    serializer_class = Historial_CambiosSerializer
