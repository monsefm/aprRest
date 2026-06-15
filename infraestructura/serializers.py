from ssr.models import  *
from infraestructura.models import *
from rest_framework import serializers
from rest_framework_gis.serializers import GeoFeatureModelSerializer, GeometrySerializerMethodField
from django.contrib.gis.geos import GEOSGeometry


class CaptacionSerializer(serializers.ModelSerializer):
    geometria4326 = GeometrySerializerMethodField()

    class Meta:
        model = Captacion
        fields = ('id', 'codigo_id_ssr_captac', 'tipo_captacion', 'profundidad_mtrs', 'diametro_mtrs', 'caudal_l_s', 'cota_msnm', 'presurizadora', 'infraestructura_captacion', 'propiedad_terreno', 'geometria_captacion', 'geometria4326')

    def get_geometria4326(self, obj):
        if obj.geometria_captacion:
            if (obj.geometria_captacion.y < -90 or obj.geometria_captacion.y > 90) and (obj.geometria_captacion.x < -180 or obj.geometria_captacion.x > 180):
                geometry = GEOSGeometry(obj.geometria_captacion).transform(4326, clone=True)
                return geometry #.wkt if geometry else None
            else:
                return obj.geometria_captacion
        else:
            return None


class AlmacenamientoSerializer(serializers.ModelSerializer):
    geometria4326 = GeometrySerializerMethodField()

    class Meta:
        model = Almacenamiento
        fields = ('id', 'codigo_id_ssr_almac', 'tipo_estanque', 'material_estanque', 'altura_mtrs', 'volumen_m3', 'cota_estanque_msnm', 'presurizadora', 'infraestructura_almacenamiento', 'propiedad_terreno', 'geometria_almacenamiento', 'geometria4326')

    def get_geometria4326(self, obj):
        if obj.geometria_almacenamiento:
            if (obj.geometria_almacenamiento.y < -90 or obj.geometria_almacenamiento.y > 90) and (obj.geometria_almacenamiento.x < -180 or obj.geometria_almacenamiento.x > 180):
                geometry = GEOSGeometry(obj.geometria_almacenamiento).transform(4326, clone=True)
                return geometry #.wkt if geometry else None
            else:
                return obj.geometria_almacenamiento
        else:
            return None



class RedesSerializer(serializers.ModelSerializer):
    geometria4326 = GeometrySerializerMethodField()

    class Meta:
        model = Redes
        fields = ('id', 'codigo_id_ssr_red', 'tipo_red', 'material_red', 'diametro_mm', 'longitud_mtrs', 'propiedad_terreno', 'geometria_red', 'geometria4326')

    def get_geometria4326(self, obj):
        if obj.geometria_red:
            first_line = obj.geometria_red[0]
            first_point = first_line[0]

            if (first_point[1] < -90 or first_point[1] > 90) and (first_point[0] < -180 or first_point[0] > 180):
                geometry = GEOSGeometry(obj.geometria_red).transform(4326, clone=True)
                return geometry #.wkt if geometry else None
            else:
                return obj.geometria_red
        else:
            return None


class PtasSerializer(serializers.ModelSerializer):
    geometria4326 = GeometrySerializerMethodField()

    class Meta:
        model = Ptas
        fields = ('id', 'ptas_ssr', 'nombre_pta','provincia','comuna', 'localidad', 'propiedad', 'rut', 'año_inicio', 'etapa', 'estado', 'camino_acceso', 'tecnologia_tratamiento', 'rca', 'hab_diseño_proyecto', 'hab_beneficiados', 'resol_sanitaria', 'sumario_sanitario', 'lugar_efluente', 'cantidad_descargada_m3_dia','usuarios_pagan_tarifa', 'punto_descarga', 'numero_peas','numero_rca','numero_resolucion_sanitaria', 'relacion_udes_arranques', 'propiedad_terreno', 'geometria_ptas', 'geometria4326')

    def get_geometria4326(self, obj):
        if obj.geometria_ptas:
            if (obj.geometria_ptas.y < -90 or obj.geometria_ptas.y > 90) and (obj.geometria_ptas.x < -180 or obj.geometria_ptas.x > 180):
                geometry = GEOSGeometry(obj.geometria_ptas).transform(4326, clone=True)
                return geometry #.wkt if geometry else None
            else:
                return obj.geometria_ptas
        else:
            return None

