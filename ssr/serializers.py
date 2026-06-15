from ssr.models import  *
from rest_framework import serializers
from rest_framework_gis.serializers import GeoFeatureModelSerializer, GeometrySerializerMethodField
from django.contrib.gis.geos import GEOSGeometry, Point


class IdentificacionSerializer(serializers.ModelSerializer):
    geometria4326 = GeometrySerializerMethodField()

    class Meta:
        model = Identificacion
        fields = ('codigo_ssr', 'gid', 'codigo_siapr', 'fuente_dato', 'nombre_sistema', 'rut', 'tipo_ssr', 'año_inicio', 'numero_resolucion_sanitaria_funcionamiento', 'resolucion', 'clasificacion_ssr', 'tipologia_asentamiento', 'numero_resolucion_proyecto', 'numero_resolucion_renovacion', 'geometria_ssr' , 'geometria4326')

    def get_geometria4326(self, obj):
        if obj.geometria_ssr:
            if (obj.geometria_ssr.y < -90 or obj.geometria_ssr.y > 90) and (obj.geometria_ssr.x < -180 or obj.geometria_ssr.x > 180):
                geometry = GEOSGeometry(obj.geometria_ssr).transform(4326, clone=True)
                return geometry #.wkt if geometry else None
            else:
                return obj.geometria_ssr
        else:
            return None


class LocalizacionSerializer(serializers.ModelSerializer):
    geometria4326 = GeometrySerializerMethodField()

    class Meta:
        model = Localizacion
        fields = ('id', 'codigo_id_ssr_localiz', 'codigo_region', 'region', 'codigo_provincia', 'provincia', 'codigo_comuna', 'comuna', 'codigo_localidad', 'localidad', 'codigo_entidad_rural', 'entidad_rural', 'geometria_ssr', 'geometria4326')

    def get_geometria4326(self, obj):
        if obj.geometria_ssr:
            if (obj.geometria_ssr.y < -90 or obj.geometria_ssr.y > 90) and (obj.geometria_ssr.x < -180 or obj.geometria_ssr.x > 180):
                geometry = GEOSGeometry(obj.geometria_ssr).transform(4326, clone=True)
                return geometry #.wkt if geometry else None
            else:
                return obj.geometria_ssr
        else:
            return None


class AdministracionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Administracion
        fields = '__all__'


class Poblacion_atendidaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Poblacion_atendida
        fields = '__all__'


class Derechos_aguaSerializer(serializers.ModelSerializer):
    geometria4326 = GeometrySerializerMethodField()

    class Meta:
        model = Derechos_agua
        fields = ('id', 'codigo_id_ssr_da', 'codigo_expediente', 'numero_solicitud', 'provincia', 'comuna','localidad', 'nombre_ssr', 'nombre_solicitante', 'unidad_resolucion_oficio_cbr', 'fecha_resolucion', 'numero_resolucion', 'toma_razon', 'tipo_uso_derecho_agua', 'tipo_derecho_agua', 'tipo_fuente', 'cuenca', 'subcuenca', 'sub_subcuenca', 'fuente_derecho_agua', 'ejercicio_derecho', 'caudal_anual_promedio_ltrs_seg', 'caudal_ecologico_promedio_ltrs_seg', 'volumen_m3', 'radio_mtrs', 'profundidad_mtrs', 'nombre_acuifero_sector_hidrogeologico', 'nombre_shac', 'definicion_derecho_agua', 'tipo_asignacion_ssr', 'detalles_convenio_gestion', 'geometria_derechos_aguas', 'geometria4326')

    def get_geometria4326(self, obj):
        if obj.geometria_derechos_aguas:
            if (obj.geometria_derechos_aguas.y < -90 or obj.geometria_derechos_aguas.y > 90) and (obj.geometria_derechos_aguas.x < -180 or obj.geometria_derechos_aguas.x > 180):
                geometry = GEOSGeometry(obj.geometria_derechos_aguas).transform(4326, clone=True)
                return geometry #.wkt if geometry else None
            else:
                return obj.geometria_derechos_aguas
        else:
            return None


class ProyectoSerializer(serializers.ModelSerializer):
    geometria4326 = GeometrySerializerMethodField()

    class Meta:
        model = Proyecto
        fields = ('id','codigo_id_ssr_proyectada', 'nombre_sistema', 'fuente_financiacion', 'monto', 'año_inversion', 'numero_arranques', 'numero_beneficiarios','detalle', 'codigo_region', 'region', 'codigo_provincia', 'provincia', 'codigo_comuna', 'comuna', 'codigo_localidad', 'localidad', 'codigo_entidad_rural', 'entidad_rural', 'estado_ssr', 'etapa_diseño', 'fecha_inicio_diseño', 'etapa_ejecucion', 'fecha_inicio_ejecucion', 'geometria_ssr', 'geometria4326')

    def get_geometria4326(self, obj):
        if obj.geometria_ssr:
            if (obj.geometria_ssr.y < -90 or obj.geometria_ssr.y > 90) and (obj.geometria_ssr.x < -180 or obj.geometria_ssr.x > 180):
                geometry = GEOSGeometry(obj.geometria_ssr).transform(4326, clone=True)
                return geometry #.wkt if geometry else None
            else:
                return obj.geometria_ssr
        else:
            return None


class Iniciativas_inversionSerializer(serializers.ModelSerializer):
    geometria4326 = GeometrySerializerMethodField()

    class Meta:
        model = Iniciativas_inversion
        fields = ('id', 'codigo_id_ssr_activa', 'nombre_sistema_activo', 'estado_inversion_activo', 'codigo_id_ssr_proyectado', 'nombre_sistema_proyectado', 'etapa_inversion_proyectado', 'codigo_bip', 'geometria_ssr_inversion', 'geometria4326')

    def get_geometria4326(self, obj):
        if obj.geometria_ssr_inversion:
            if (obj.geometria_ssr_inversion.y < -90 or obj.geometria_ssr_inversion.y > 90) and (obj.geometria_ssr_inversion.x < -180 or obj.geometria_ssr_inversion.x > 180):
                geometry = GEOSGeometry(obj.geometria_ssr_inversion).transform(4326, clone=True)
                return geometry #.wkt if geometry else None
            else:
                return obj.geometria_ssr_inversion
        else:
            return None

