#from django.db import models
import os
from django.contrib.gis.db import models
from ssr.models import Identificacion
from choices import *
from unidecode import unidecode
from django.core.validators import MaxValueValidator
       
### INFRAESTRUCTURA SCHEME ###
class Captacion(models.Model):
    codigo_id_ssr_captac = models.ForeignKey(Identificacion,on_delete=models.SET_NULL, null=True, db_column='codigo_id_ssr_captac')
    tipo_captacion = models.CharField(max_length=15, null=True, blank=True)
    profundidad_mtrs = models.DecimalField(max_digits=15, decimal_places=10, null=True, blank=True)
    diametro_mtrs = models.DecimalField(max_digits=15, decimal_places=10, null=True, blank=True)
    caudal_l_s = models.DecimalField(max_digits=15, decimal_places=10, null=True, blank=True)
    cota_msnm = models.DecimalField(max_digits=15, decimal_places=10, null=True, blank=True)
    presurizadora = models.CharField(max_length=2, null=True, blank=True)
    infraestructura_captacion = models.CharField(max_length=300, null=True, blank=True)
    propiedad_terreno = models.CharField(max_length=300, null=True, blank=True)
    geometria_captacion = models.PointField(srid=31978, null=True, blank=True)

    def save(self, *args, **kwargs):
        self.presurizadora = unidecode(self.presurizadora).upper() if self.presurizadora else self.presurizadora
        self.infraestructura_captacion = unidecode(self.infraestructura_captacion).upper() if self.infraestructura_captacion else self.infraestructura_captacion
        self.propiedad_terreno = unidecode(self.propiedad_terreno).upper() if self.propiedad_terreno else self.propiedad_terreno
        super(Captacion, self).save(*args, **kwargs)

    class Meta:
        managed = False
        db_table = 'captacion'
        app_label = 'infraestructura'


class Almacenamiento(models.Model):
    codigo_id_ssr_almac = models.ForeignKey(Identificacion,on_delete=models.SET_NULL, null=True, db_column='codigo_id_ssr_almac')
    tipo_estanque = models.CharField(max_length=15, null=True, blank=True)
    material_estanque = models.CharField(max_length=15, null=True, blank=True)
    altura_mtrs = models.IntegerField(null=True, blank=True, db_column='altura_estanque_sobre_terreno_mtrs')
    volumen_m3 = models.IntegerField(null=True, blank=True)
    cota_estanque_msnm = models.DecimalField(max_digits=15, decimal_places=10, null=True, blank=True)
    presurizadora = models.CharField(max_length=5, null=True, blank=True)
    infraestructura_almacenamiento = models.CharField(max_length=302, null=True, blank=True)
    propiedad_terreno = models.CharField(max_length=300, null=True, blank=True)
    geometria_almacenamiento = models.PointField(srid=31978, null=True, blank=True)

    def save(self, *args, **kwargs):
        self.infraestructura_almacenamiento = unidecode(self.infraestructura_almacenamiento).upper() if self.infraestructura_almacenamiento else self.infraestructura_almacenamiento
        self.propiedad_terreno = unidecode(self.propiedad_terreno).upper() if self.propiedad_terreno else self.propiedad_terreno
        super(Almacenamiento, self).save(*args, **kwargs)

    class Meta:
        managed = False
        db_table = 'almacenamiento'
        app_label = 'infraestructura'



class Redes(models.Model):
    codigo_id_ssr_red = models.ForeignKey(Identificacion,on_delete=models.SET_NULL, null=True, db_column='codigo_id_ssr_red')
    tipo_red = models.CharField(max_length=254, null=True, blank=True)
    material_red = models.CharField(max_length=30, null=True, blank=True)
    diametro_mm = models.CharField(max_length=254, null=True, blank=True, db_column='diametro_minimo_mm')
    longitud_mtrs = models.IntegerField(validators=[MaxValueValidator(9999999999)], null=True, blank=True)
    propiedad_terreno = models.CharField(max_length=300, null=True, blank=True)
    geometria_red = models.MultiLineStringField(srid=31978, null=True, blank=True)

    def save(self, *args, **kwargs):
        self.material_red = unidecode(self.material_red).upper() if self.material_red else self.material_red
        self.diametro_mm = unidecode(self.diametro_mm).upper() if self.diametro_mm else self.diametro_mm
        self.propiedad_terreno = unidecode(self.propiedad_terreno).upper() if self.propiedad_terreno else self.propiedad_terreno
        super(Redes, self).save(*args, **kwargs)

    class Meta:
        managed = False
        db_table = 'redes'
        app_label = 'infraestructura'


class Ptas(models.Model):
    ptas_ssr = models.ForeignKey(Identificacion,on_delete=models.SET_NULL, null=True, db_column='ptas_ssr')
    nombre_pta = models.CharField(max_length=150, null=True, blank=True)
    localidad = models.CharField(max_length=254, null=True, blank=True)
    provincia = models.CharField(max_length=254, null=True, blank=True)
    comuna = models.CharField(max_length=254, null=True, blank=True)
    propiedad = models.CharField(max_length=20, null=True, blank=True)
    rut = models.CharField(max_length=12, null=True)
    año_inicio = models.IntegerField(null=True, blank=True)
    etapa = models.CharField(max_length=20, null=True, blank=True)
    estado =  models.CharField(max_length=20, null=True, blank=True)
    camino_acceso = models.CharField(max_length=20, null=True, blank=True)
    tecnologia_tratamiento = models.CharField(max_length=254, null=True, blank=True)
    rca = models.CharField(max_length=4, null=True, blank=True)
    hab_diseño_proyecto = models.IntegerField(null=True, blank=True, db_column='numero_unidades_domiciliarias_beneficiarias_proyecto_inicial')
    hab_beneficiados = models.IntegerField(null=True, blank=True, db_column='numero_unidades_domiciliarias_beneficiarias_actuales')
    resol_sanitaria = models.CharField(max_length=4, null=True, blank=True)
    sumario_sanitario = models.CharField(max_length=4, null=True, blank=True)
    lugar_efluente = models.CharField(max_length=50, null=True, blank=True)
    cantidad_descargada_m3_dia = models.IntegerField(null=True, blank=True)
    usuarios_pagan_tarifa = models.CharField(max_length=5, null=True, blank=True)
    punto_descarga = models.CharField(max_length=50, null=True, blank=True)
    numero_peas = models.IntegerField(null=True, blank=True)
    numero_rca = models.CharField(max_length=150, null=True, blank=True)
    numero_resolucion_sanitaria = models.CharField(max_length=150, null=True, blank=True)
    relacion_udes_arranques = models.DecimalField(max_digits=15, decimal_places=10, null=True, blank=True)
    propiedad_terreno = models.CharField(max_length=300, null=True, blank=True)
    geometria_ptas = models.PointField(srid=31978, null=True,blank=True)

    def save(self, *args, **kwargs):
        self.nombre_pta = unidecode(self.nombre_pta).upper() if self.nombre_pta else self.nombre_pta
        self.localidad = self.localidad.upper() if self.localidad else self.localidad
        self.rut = self.rut.upper() if self.rut else self.rut
        self.tecnologia_tratamiento = self.tecnologia_tratamiento.upper() if self.tecnologia_tratamiento else self.tecnologia_tratamiento
        self.lugar_efluente = unidecode(self.lugar_efluente).upper() if self.lugar_efluente else self.lugar_efluente
        self.punto_descarga = unidecode(self.punto_descarga).upper() if self.punto_descarga else self.punto_descarga 
        self.numero_rca = unidecode(self.numero_rca).upper() if self.numero_rca else self.numero_rca
        self.numero_resolucion_sanitaria = unidecode(self.numero_resolucion_sanitaria).upper() if self.numero_resolucion_sanitaria else self.numero_resolucion_sanitaria
        self.propiedad_terreno = unidecode(self.propiedad_terreno).upper() if self.propiedad_terreno else self.propiedad_terreno
        super(Ptas, self).save(*args, **kwargs)

    class Meta:
        managed = False
        db_table = 'ptas'
        app_label = 'infraestructura'

