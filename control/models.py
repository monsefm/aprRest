#from django.db import models
import os
from django.contrib.auth.models import User
from django.contrib.gis.db import models
from choices import *
from unidecode import unidecode

class Usuario(User):    
    telefono = models.CharField(max_length=15, null=True, blank=True)
    institucion = models.CharField(max_length=20, null=True, blank=True, choices=INSTITUCION_LIST)
    perfil = models.CharField(max_length=20, null=True, blank=True, choices=PERFIL_LIST)
    codigo_municipio = models.IntegerField(null=True, blank=True)
    municipio = models.CharField(max_length=150, null=True, blank=True)
    primer_acceso = models.IntegerField(default=0)

    def __str__(self):
        return f'{self.username} - {self.email}'

    class Meta:   
        managed = False
        db_table = 'usuario'
        app_label = 'control'


