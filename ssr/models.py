#from django.db import models
import os
from django.contrib.gis.db import models
from choices import *
from unidecode import unidecode
from django.core.validators import MaxValueValidator
from django.db import connection

### SSR SCHEME ###
class Identificacion(models.Model):
    codigo_ssr = models.CharField(primary_key=True,max_length=8)
    gid = models.IntegerField(db_column='id')
    codigo_siapr = models.IntegerField(null=True, blank=True)
    fuente_dato = models.CharField(max_length=255, null=True, blank=True)
    nombre_sistema = models.CharField(max_length=300, null=True, blank=True)
    rut = models.CharField(max_length=15, null=True, blank=True)
    tipo_ssr = models.CharField(max_length=22, null=True, blank=True)
    año_inicio = models.IntegerField(null=True, blank=True)
    numero_resolucion_sanitaria_funcionamiento = models.CharField(null=True, max_length=400, blank=True)
    resolucion = models.CharField(max_length=4, null=True, blank=True)
    #estado = models.CharField(max_length=15, null=True, choices=TIPO_ESTADO_I)
    clasificacion_ssr = models.CharField(max_length=35, null=True, blank=True)
    tipologia_asentamiento  = models.CharField(max_length=20, null=True, blank=True)
    numero_resolucion_proyecto = models.CharField(max_length=300, null=True, blank=True)
    numero_resolucion_renovacion = models.CharField(max_length=300, null=True, blank=True)
    geometria_ssr = models.PointField(srid=31978, null=True, blank=True)

    def save(self, *args, **kwargs):
        if not self.gid:
            with connection.cursor() as cursor:
                cursor.execute("SELECT nextval('ssr.identificacion_gid_seq')")
                nextval_result = cursor.fetchone()
                self.gid = nextval_result[0]
        self.fuente_dato = unidecode(self.fuente_dato).upper() if self.fuente_dato else self.fuente_dato
        self.nombre_sistema = self.nombre_sistema.upper() if self.nombre_sistema else self.nombre_sistema
        self.rut = self.rut.upper() if self.rut else self.rut
        self.resolucion = unidecode(self.resolucion).upper() if self.resolucion else self.resolucion
        self.numero_resolucion_sanitaria_funcionamiento = unidecode(self.numero_resolucion_sanitaria_funcionamiento).upper() if self.numero_resolucion_sanitaria_funcionamiento else self.numero_resolucion_sanitaria_funcionamiento
        self.numero_resolucion_proyecto = unidecode(self.numero_resolucion_proyecto).upper() if self.numero_resolucion_proyecto else self.numero_resolucion_proyecto
        self.numero_resolucion_renovacion = unidecode(self.numero_resolucion_renovacion).upper() if self.numero_resolucion_renovacion else self.numero_resolucion_renovacion
        super(Identificacion, self).save(*args, **kwargs)

    
    class Meta:
        managed = False
        db_table = 'identificacion'
        app_label = 'ssr'


class Localizacion(models.Model):
    #id_localiz = models.AutoField(primary_key=True)
    codigo_id_ssr_localiz = models.ForeignKey(Identificacion,on_delete=models.SET_NULL, null=True, db_column='codigo_id_ssr_localiz')
    codigo_region = models.IntegerField(null=True, blank=True)
    region = models.CharField(max_length=254, null=True, blank=True)
    codigo_provincia = models.IntegerField(null=True, blank=True)
    provincia = models.CharField(max_length=254, null=True, blank=True)
    codigo_comuna = models.IntegerField(null=True, blank=True)
    comuna = models.CharField(max_length=254, null=True, blank=True)
    codigo_localidad = models.CharField(max_length=3, null=True, blank=True)
    localidad = models.CharField(max_length=254, null=True, blank=True)
    codigo_entidad_rural = models.CharField(max_length=254, null=True, blank=True)
    entidad_rural = models.CharField(max_length=254, null=True, blank=True)
    geometria_ssr = models.PointField(srid=31978, null=True, blank=True)

    def save(self, *args, **kwargs):
        self.region = unidecode(self.region).upper() if self.region else self.region
        self.provincia = self.provincia.upper() if self.provincia else self.provincia
        self.comuna = unidecode(self.comuna).upper() if self.comuna else self.comuna
        self.codigo_localidad = unidecode(self.codigo_localidad).upper() if self.codigo_localidad else self.codigo_localidad
        self.localidad = unidecode(self.localidad).upper() if self.localidad else self.localidad
        self.codigo_entidad_rural = unidecode(self.codigo_entidad_rural).upper() if self.codigo_entidad_rural else self.codigo_entidad_rural
        self.entidad_rural = unidecode(self.entidad_rural).upper() if self.entidad_rural else self.entidad_rural
        super(Localizacion, self).save(*args, **kwargs)

    class Meta:
        managed = False
        db_table = 'localizacion'
        app_label = 'ssr'


class Administracion(models.Model):
    codigo_id_ssr_admin = models.ForeignKey(Identificacion,on_delete=models.SET_NULL, null=True, db_column='codigo_id_ssr_admin')
    situacion_administracion = models.CharField(max_length=12, null=True, blank=True)
    tipo_operador = models.CharField(max_length=20, null=True, blank=True)
    tipo_fondo_financiamiento = models.CharField(max_length=254, null=True, blank=True)
    mail = models.CharField(max_length=150, null=True, blank=True)
    nombre_contacto = models.CharField(max_length=300, null=True, blank=True)
    cargo_contacto = models.CharField(max_length=50, null=True, blank=True)
    telefono_contacto =  models.IntegerField(null=True, blank=True)
    entidades_financiadoras = models.CharField(max_length=100, null=True, blank=True)
    geometria_ssr = models.PointField(srid=31978, null=True, blank=True)

    def save(self, *args, **kwargs):
        self.mail = unidecode(self.mail).upper() if self.mail else self.mail
        self.nombre_contacto = unidecode(self.nombre_contacto).upper() if self.nombre_contacto else self.nombre_contacto
        self.cargo_contacto = unidecode(self.cargo_contacto).upper() if self.cargo_contacto else self.cargo_contacto
        super(Administracion, self).save(*args, **kwargs)

    class Meta:
        managed = False
        db_table = 'administracion'
        app_label = 'ssr'



class Poblacion_atendida(models.Model):
    codigo_id_ssr_pob_atendida = models.ForeignKey(Identificacion,on_delete=models.SET_NULL, null=True, db_column='codigo_id_ssr_pob_atendida')
    numero_arranques =  models.IntegerField(null=True, blank=True)
    numero_habitantes_abastecidos =  models.IntegerField(null=True, blank=True)
    cantidad_centros_educacion_beneficiarios =  models.IntegerField(null=True, blank=True)
    cantidad_centros_salud_beneficiarios =  models.IntegerField(null=True, blank=True)
    cantidad_equipamientos_bomberos_beneficiarios =  models.IntegerField(null=True, blank=True)
    cantidad_equipamientos_carabineros_beneficiarios =  models.IntegerField(null=True, blank=True)
    numero_equipamientos_totales =  models.IntegerField(null=True, blank=True)
    cantidad_equipamientos_comunitarios_beneficiarios =  models.IntegerField(null=True, blank=True)
    geometria_ssr = models.PointField(srid=31978, null=True, blank=True)

    class Meta:
        managed = False
        db_table = 'poblacion_atendida'
        app_label = 'ssr'


class Derechos_agua(models.Model):
    codigo_id_ssr_da = models.ForeignKey(Identificacion,on_delete=models.SET_NULL, null=True, db_column='codigo_id_ssr_da')
    codigo_expediente = models.CharField(max_length=254, null=True, blank=True)
    numero_solicitud = models.IntegerField(null=True, blank=True)
    provincia = models.CharField(max_length=254, null=True, blank=True)
    comuna = models.CharField(max_length=254, null=True, blank=True)
    localidad = models.CharField(max_length=254, null=True, blank=True)
    nombre_ssr = models.CharField(max_length=254, null=True, blank=True)
    nombre_solicitante = models.CharField(max_length=254, null=True, blank=True)
    unidad_resolucion_oficio_cbr = models.CharField(max_length=254, null=True, blank=True)
    fecha_resolucion =  models.DateField(auto_now=False, auto_now_add=False, null=True, blank=True)
    numero_resolucion = models.IntegerField(null=True, blank=True)
    toma_razon =  models.DateField(auto_now=False, auto_now_add=False, null=True, blank=True)
    tipo_uso_derecho_agua = models.CharField(max_length=22, null=True, blank=True)
    tipo_derecho_agua = models.CharField(max_length=152, null=True, blank=True)
    tipo_fuente = models.CharField(max_length=152, null=True, blank=True)
    cuenca = models.CharField(max_length=254, null=True, blank=True)
    subcuenca = models.CharField(max_length=254, null=True, blank=True)
    sub_subcuenca = models.CharField(max_length=254, null=True, blank=True)
    fuente_derecho_agua = models.CharField(max_length=254, null=True, blank=True)
    ejercicio_derecho = models.CharField(max_length=30, null=True, blank=True)
    caudal_anual_promedio_ltrs_seg  = models.DecimalField(max_digits=9, decimal_places=3, null=True, blank=True)
    caudal_ecologico_promedio_ltrs_seg  = models.DecimalField(max_digits=9, decimal_places=3, null=True, blank=True)
    volumen_m3 = models.IntegerField(null=True, blank=True)
    radio_mtrs = models.IntegerField(null=True, blank=True)
    profundidad_mtrs = models.IntegerField(null=True, blank=True)
    nombre_acuifero_sector_hidrogeologico = models.CharField(max_length=300, null=True, blank=True)
    nombre_shac = models.CharField(max_length=300, null=True, blank=True)
    definicion_derecho_agua = models.CharField(max_length=300, null=True, blank=True)
    tipo_asignacion_ssr = models.CharField(max_length=25, null=True, blank=True)
    detalles_convenio_gestion = models.CharField(max_length=300, null=True, blank=True)
    geometria_derechos_aguas = models.PointField(srid=31978, null=True, blank=True)

    def save(self, *args, **kwargs):
        self.codigo_expediente = unidecode(self.codigo_expediente).upper() if self.codigo_expediente else self.codigo_expediente
        self.provincia = unidecode(self.provincia).upper() if self.provincia else self.provincia
        self.comuna = unidecode(self.comuna).upper() if self.comuna else self.comuna
        self.nombre_ssr = unidecode(self.nombre_ssr).upper() if self.nombre_ssr else self.nombre_ssr
        self.unidad_resolucion_oficio_cbr = unidecode(self.unidad_resolucion_oficio_cbr).upper() if self.unidad_resolucion_oficio_cbr else self.unidad_resolucion_oficio_cbr
        self.cuenca = unidecode(self.cuenca).upper() if self.cuenca else self.cuenca
        self.subcuenca = self.subcuenca.upper() if self.subcuenca else self.subcuenca
        self.sub_subcuenca = unidecode(self.sub_subcuenca).upper() if self.sub_subcuenca else self.sub_subcuenca
        self.fuente_derecho_agua = unidecode(self.fuente_derecho_agua).upper() if self.fuente_derecho_agua else self.fuente_derecho_agua
        self.nombre_solicitante = unidecode(self.nombre_solicitante).upper() if self.nombre_solicitante else self.nombre_solicitante
        self.nombre_acuifero_sector_hidrogeologico = unidecode(self.nombre_acuifero_sector_hidrogeologico).upper() if self.nombre_acuifero_sector_hidrogeologico else self.nombre_acuifero_sector_hidrogeologico
        self.nombre_shac = unidecode(self.nombre_shac).upper() if self.nombre_shac else self.nombre_shac
        self.definicion_derecho_agua = unidecode(self.definicion_derecho_agua).upper() if self.definicion_derecho_agua else self.definicion_derecho_agua
        self.detalles_convenio_gestion = unidecode(self.detalles_convenio_gestion).upper() if self.detalles_convenio_gestion else self.detalles_convenio_gestion
        super(Derechos_agua, self).save(*args, **kwargs)

    class Meta:
        managed = False
        db_table = 'derechos_agua'
        app_label = 'ssr'


class Proyecto(models.Model):
    codigo_id_ssr_proyectada =  models.CharField( max_length=8, db_column='codigo_id_ssr_proyectada')
    nombre_sistema = models.CharField(max_length=300, null=True, blank=True)
    #etapa = models.CharField(max_length=50, null=True, blank=True)
    fuente_financiacion = models.CharField(max_length=50, null=True, blank=True)
    monto = models.IntegerField(null=True, blank=True)
    año_inversion = models.IntegerField(null=True, blank=True)
    numero_arranques = models.IntegerField(null=True, blank=True)
    numero_beneficiarios = models.IntegerField(null=True, blank=True)
    detalle = models.CharField(max_length=200, null=True, blank=True)
    codigo_region = models.IntegerField(null=True, blank=True)
    region = models.CharField(max_length=254, null=True, blank=True)
    codigo_provincia = models.IntegerField(null=True, blank=True)
    provincia = models.CharField(max_length=254, null=True, blank=True)
    codigo_comuna = models.IntegerField(null=True, blank=True)
    comuna = models.CharField(max_length=254, null=True, blank=True)
    codigo_localidad = models.CharField(max_length=3, null=True, blank=True)
    localidad = models.CharField(max_length=254, null=True, blank=True)
    codigo_entidad_rural = models.CharField(max_length=254, null=True, blank=True)
    entidad_rural = models.CharField(max_length=254, null=True, blank=True)
    estado_ssr = models.CharField(max_length=20, null=True, blank=True)
    etapa_diseño = models.CharField(max_length=50, null=True, blank=True)
    fecha_inicio_diseño =  models.DateField(auto_now=False, auto_now_add=False, null=True, blank=True)
    etapa_ejecucion = models.CharField(max_length=50, null=True, blank=True)
    fecha_inicio_ejecucion =  models.DateField(auto_now=False, auto_now_add=False, null=True, blank=True)
    geometria_ssr = models.PointField(srid=31978, null=True, blank=True)

    def save(self, *args, **kwargs):
        self.nombre_sistema = self.nombre_sistema.upper() if self.nombre_sistema else self.nombre_sistema
        self.detalle = unidecode(self.detalle).upper() if self.detalle else self.detalle
        self.region = unidecode(self.region).upper() if self.region else self.region
        self.provincia = self.provincia.upper() if self.provincia else self.provincia
        self.comuna = unidecode(self.comuna).upper() if self.comuna else self.comuna
        self.codigo_localidad = unidecode(self.codigo_localidad).upper() if self.codigo_localidad else self.codigo_localidad
        self.localidad = unidecode(self.localidad).upper() if self.localidad else self.localidad
        self.codigo_entidad_rural = unidecode(self.codigo_entidad_rural).upper() if self.codigo_entidad_rural else self.codigo_entidad_rural
        self.entidad_rural = unidecode(self.entidad_rural).upper() if self.entidad_rural else self.entidad_rural
        super(Proyecto, self).save(*args, **kwargs)

    class Meta:
        managed = False
        db_table = 'nuevas_instalaciones'
        app_label = 'ssr'



class Iniciativas_inversion(models.Model):
    codigo_id_ssr_activa = models.ForeignKey(Identificacion,on_delete=models.SET_NULL, null=True, db_column='codigo_id_ssr_activa')
    nombre_sistema_activo = models.CharField(max_length=300, null=True, blank=True)
    estado_inversion_activo = models.CharField(max_length=15, null=True, blank=True)
    codigo_id_ssr_proyectado = models.CharField(max_length=8, null=True, blank=True)
    nombre_sistema_proyectado = models.CharField(max_length=300, null=True, blank=True)
    etapa_inversion_proyectado = models.CharField(max_length=50, null=True, blank=True)
    codigo_bip = models.IntegerField(null=True, blank=True)
    geometria_ssr_inversion = models.PointField(srid=31978, null=True, blank=True)

    def save(self, *args, **kwargs):
        self.nombre_sistema_activo = unidecode(self.nombre_sistema_activo).upper() if self.nombre_sistema_activo else self.nombre_sistema_activo
        self.nombre_sistema_proyectado = unidecode(self.nombre_sistema_proyectado).upper() if self.nombre_sistema_proyectado else self.nombre_sistema_proyectado
        super(Iniciativas_inversion, self).save(*args, **kwargs)

    class Meta:
        managed = False
        db_table = 'iniciativas_inversion'
        app_label = 'ssr'



