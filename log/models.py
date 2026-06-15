import os
from django.contrib.gis.db import models
from unidecode import unidecode
# Create your models here.

class Historial_Cambios(models.Model):
    fecha = models.DateTimeField(null=True, blank=True)
    usuario = models.TextField(null=True, blank=True)
    tipo_operacion = models.TextField(null=True, blank=True)
    esquema = models.TextField(null=True, blank=True)
    tabla_modificada = models.TextField(null=True, blank=True)
    registro_modificado = models.IntegerField(null=True, blank=True)
    columna_modificada = models.TextField(null=True, blank=True)
    valor_anterior = models.TextField(null=True, blank=True)
    valor_nuevo = models.TextField(null=True, blank=True)

    def __str__(self):
        return f'{self.fecha} - {self.usuario} - {self.tipo_operacion}'

    class Meta:
        managed = False
        db_table = 'historial_cambios'
        app_label = 'log'
