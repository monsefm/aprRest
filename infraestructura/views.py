from django.shortcuts import render, redirect
from infraestructura.models import *
from rest_framework import viewsets, filters
from infraestructura.serializers import *
import django_filters.rest_framework
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.http import HttpResponse, JsonResponse
import json
from django.views.decorators.csrf import csrf_exempt
import os
from django.conf import settings
from django.contrib.gis.geos import GEOSGeometry, LineString, MultiLineString
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from xml.etree import ElementTree as ET
import zipfile
import tempfile
import shutil
import geopandas as gpd
from django.contrib.gis import geos
import gpxpy
from pyproj import Transformer

class CaptacionViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,) 
    queryset = Captacion.objects.all()
    serializer_class = CaptacionSerializer
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend, filters.SearchFilter]

    def get_queryset(self):
        queryset = Captacion.objects.all()
        ssr = self.request.query_params.get('ssr')
        if ssr:
            queryset = queryset.filter(codigo_id_ssr_captac=ssr)
        return queryset


class AlmacenamientoViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,) 
    queryset = Almacenamiento.objects.all()
    serializer_class = AlmacenamientoSerializer
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend, filters.SearchFilter]
    
    def get_queryset(self):
        queryset = Almacenamiento.objects.all()
        ssr = self.request.query_params.get('ssr')
        if ssr:
            queryset = queryset.filter(codigo_id_ssr_almac=ssr)
        return queryset


class RedesViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,) 
    queryset = Redes.objects.all()
    serializer_class = RedesSerializer
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend, filters.SearchFilter]
    
    def get_queryset(self):
        queryset = Redes.objects.all()
        ssr = self.request.query_params.get('ssr')
        if ssr:
            queryset = queryset.filter(codigo_id_ssr_red=ssr)
        return queryset


class PtasViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,) 
    queryset = Ptas.objects.all()
    serializer_class = PtasSerializer
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend, filters.SearchFilter]

    def get_queryset(self):
        queryset = Ptas.objects.all()
        ssr = self.request.query_params.get('ssr')
        if ssr:
            queryset = queryset.filter(ptas_ssr=ssr)
        return queryset




@csrf_exempt
def saveRedGeomKML(request):
    if request.method == 'POST' and request.FILES.get('geometria_ssr'):
        file  = request.FILES['geometria_ssr']
        pk_model = request.POST['id']

        print(pk_model)
        # Guarda el archivo .kml en el directorio media
        nombre_archivo = default_storage.save(file.name, file)
        ruta_archivo = os.path.join(settings.MEDIA_ROOT, nombre_archivo)
        print(ruta_archivo)

        with open(ruta_archivo, 'r') as kml_file:
            kml_data = kml_file.read()

        # Extrae la geometría del archivo KML
        coordinates_list = []
        root = ET.fromstring(kml_data)
        namespace = {"kml": "http://www.opengis.net/kml/2.2"}
        placemarks = root.findall(".//kml:Placemark", namespace)

        for placemark in placemarks:
            lines = placemark.findall(".//kml:LineString/kml:coordinates", namespace)

            for line in lines:
                #coordinates = [tuple(map(float, c.split(','))) for c in line.text.strip().split()] #Coordinadas con z
                coordinates = [tuple(map(float, c.split(',')[:2])) for c in line.text.strip().split()]
                coordinates_list.append(coordinates)

        first_line = coordinates_list[0]
        first_point = first_line[0]
        srid_opt = 31978

        if(first_point[1] > -90 or first_point[1] < 90) and (first_point[0] > -180 or first_point[0] < 180):
            srid_opt = 4326

        geometria_ssr = MultiLineString([LineString(coords) for coords in coordinates_list], srid=srid_opt)
        geometria31978 = geometria_ssr

        if int(srid_opt) == 4326:
            geometria31978 = None
            geometria31978 = GEOSGeometry(geometria_ssr).transform(31978, clone=True)

        try:
            Redes.objects.filter(codigo_id_ssr_red=pk_model).update(geometria_red=geometria31978)

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': 'Error en actualización de geometria de red', 'extra': str(e)}, status=400)

        else:
            if settings.MEDIA_ROOT in ruta_archivo:
                default_storage.delete(ruta_archivo)

            return JsonResponse({'status': 'success', 'message': 'kml saved', 'geom': str(geometria31978), 'first_point': first_point, 'coords_list': coordinates_list }, status=200)


        return JsonResponse({'status': 'error', 'message': 'Estructura inválida de archivo KML. Se debe ingresar estructura MULTILINE'}, status=400)


@csrf_exempt
def saveRedGeomZIP(request):
    if request.method == 'POST' and request.FILES.get('geometria_ssr'):
        geometria_ssr_file  = request.FILES['geometria_ssr']
        pk_model = request.POST['id']

        geometria = None
        tiene_dir = 0
        directorio_destino = ''
        # Guarda el archivo .shp en el directorio media
        file_path = os.path.join(settings.MEDIA_ROOT, geometria_ssr_file.name)
        default_storage.save(file_path, geometria_ssr_file)

        #print(file_path)
        with zipfile.ZipFile(file_path, 'r') as zip_ref:
            #Revisar se hay directorio
            lista_archivos = zip_ref.namelist()
            cantidad_archivos = len(lista_archivos)

            for archivo in lista_archivos:
                if archivo[-1] == '/':
                    tiene_dir = 1
                    directorio_destino = os.path.join(settings.MEDIA_ROOT, archivo)
               # print(f"Archivo: {archivo}")

            if int(tiene_dir) == 1:
                zip_ref.extractall(settings.MEDIA_ROOT)
            else:
                dir_name = geometria_ssr_file.name.split('.')
                directorio_destino = os.path.join(settings.MEDIA_ROOT, dir_name[0])
                zip_ref.extractall(directorio_destino)


        geom_file = None
        geom_tipo = 'shp loading'
        for file_name in os.listdir(directorio_destino):
            if file_name.lower().endswith('.shp') or file_name.lower().endswith('.gpx'):
                geom_file = os.path.join(directorio_destino, file_name)
                break

        if geom_file and geom_tipo == 'shp loading':
            gdf = gpd.read_file(geom_file)
            gdf.set_crs(epsg=31978, inplace=True)
            geometria = gdf.geometry
            
            geometria_ssr = list()
            for mg in geometria:
                if mg.geom_type == 'MultiLineString':
                    multi = []
                    multi = [GEOSGeometry(str(line)) for line in mg.geoms]
                    geometria_ssr+=multi
                else:
                    geometria_ssr.append(GEOSGeometry(str(mg)))

            geometria_ssr = MultiLineString(geometria_ssr, srid=31978)

            try:
                Redes.objects.filter(codigo_id_ssr_red=pk_model).update(geometria_red=geometria_ssr)
            except Exception as e:
                return JsonResponse({'status': 'error', 'message': 'Error en actualización de geometria', 'model': 'Redes'}, status=400)

            else:
                #Delete .zip
                if settings.MEDIA_ROOT in file_path:
                    default_storage.delete(file_path)

                #Delete files
                if settings.MEDIA_ROOT in directorio_destino:
                    shutil.rmtree(directorio_destino)

                return JsonResponse({'status': 'success', 'message': geom_tipo, 'geom': str(geometria_ssr), 'model': 'Redes'}, status=200)
            
        return JsonResponse({'status': 'error', 'message': 'Shapefile no encontrado'}, status=400)
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)




@csrf_exempt
def saveRedGeomGPX(request):
    if request.method == 'POST' and request.FILES.get('geometria_ssr'):
        geometria_ssr_file = request.FILES['geometria_ssr']
        pk_model = request.POST['id']

        srid_opt = 31978
        coords_31978 = []
        coords_list = []
        coord_line = []

        # Guarda el archivo .gpx en el directorio media
        file_path = os.path.join(settings.MEDIA_ROOT, geometria_ssr_file.name)
        default_storage.save(file_path, geometria_ssr_file)

        with open(file_path, 'r') as gpx_file:
            gpx = gpxpy.parse(gpx_file)
            geometries = []

            for track in gpx.tracks:
                coord_line = []
                for segment in track.segments:
                    coord_line = [(float(point.longitude), float(point.latitude)) for point in segment.points]
                    #coords_list[0] = coords_list[0] + [(float(point.longitude), float(point.latitude)) for point in segment.points]
                coords_list.append(coord_line)
        if len(coords_list) > 0:
            if (coords_list[0][0][0] > -180 or coords_list[0][0][0] < 180) and (coords_list[0][0][1] > -90 or coords_list[0][0][1] < 90):
                srid_opt = 4326

            try:
                geometria_ssr = list()
                geometria_ssr = MultiLineString([LineString(coords) for coords in coords_list], srid=srid_opt)
                geometria31978 = geometria_ssr

                if int(srid_opt) == 4326:
                    geometria31978 = None
                    geometria31978 = GEOSGeometry(geometria_ssr).transform(31978, clone=True)


                #geometria_ssr = [(GEOSGeometry(str(mg))) for mg in coords_31978]
                #geometria_ssr = MultiLineString(geometria_ssr, srid=31978)

                Redes.objects.filter(codigo_id_ssr_red=pk_model).update(geometria_red=geometria31978)

                return JsonResponse({'status': 'success', 'message': 'GPX cargado y guardado correctamente', 'model': 'Redes'}, status=200)

            except Exception as e:
                # Si ocurre algún error, devuelve un mensaje de error
                return JsonResponse({'status': 'error', 'message': f'Error en la carga y guardado de GPX: {str(e)}', 'coords': coords_list}, status=400)

            else:
                if settings.MEDIA_ROOT in file_path:
                    default_storage.delete(file_path)
        return JsonResponse({'status': 'error', 'message': f'Error al extraer coordenadas'}, status=400)

    return JsonResponse({'status': 'error', 'message': 'Solicitud inválida'}, status=400)
