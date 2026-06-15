from django.shortcuts import render, redirect
from ssr.models import *
from infraestructura.models import *
from rest_framework import viewsets, filters
from ssr.serializers import *
import django_filters.rest_framework
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from django.http import HttpResponse, JsonResponse
from rest_framework import status as Response_status
import json
from django.views.decorators.csrf import csrf_exempt
import os
from django.conf import settings
from django.contrib.gis.geos import GEOSGeometry, Polygon, Point
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from xml.etree import ElementTree as ET
import zipfile
import tempfile
import shutil
import geopandas as gpd
from django.contrib.gis.geos import Point, GEOSGeometry
from django.db.models import Q

# Create your views here.
class IdentificacionViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,)
    queryset = Identificacion.objects.all().order_by('-codigo_ssr')
    serializer_class = IdentificacionSerializer
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend, filters.SearchFilter]
    #lookup_field = 'codigo_ssr'

class LocalizacionViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,)
    queryset = Localizacion.objects.all()
    serializer_class = LocalizacionSerializer
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend, filters.SearchFilter]
    lookup_field = 'codigo_id_ssr_localiz'


class AdministracionViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,)
    queryset = Administracion.objects.all()
    serializer_class = AdministracionSerializer
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend, filters.SearchFilter]
    
    def get_queryset(self):
        queryset = Administracion.objects.all()
        ssr = self.request.query_params.get('ssr')
        if ssr:
            queryset = queryset.filter(codigo_id_ssr_admin=ssr)
        return queryset


class Poblacion_atendidaViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,)
    queryset = Poblacion_atendida.objects.all()
    serializer_class = Poblacion_atendidaSerializer
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend, filters.SearchFilter]

    def get_queryset(self):
        queryset = Poblacion_atendida.objects.all()
        ssr = self.request.query_params.get('ssr')
        if ssr:
            queryset = queryset.filter(codigo_id_ssr_pob_atendida=ssr)
        return queryset


class Derechos_aguaViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,)
    queryset = Derechos_agua.objects.all()
    serializer_class = Derechos_aguaSerializer
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend, filters.SearchFilter]

    def get_queryset(self):
        queryset = Derechos_agua.objects.all()
        ssr = self.request.query_params.get('ssr')
        order_tipo = self.request.query_params.get('order_tipo')
        if ssr:
            queryset = queryset.filter(codigo_id_ssr_da=ssr)
        if order_tipo:
            queryset = queryset.order_by('tipo_derecho_agua','id')
        return queryset


class ProyectoViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,)
    queryset = Proyecto.objects.all().order_by('-codigo_id_ssr_proyectada')
    serializer_class = ProyectoSerializer
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend, filters.SearchFilter]


class Iniciativas_inversionViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,)
    queryset = Iniciativas_inversion.objects.all().order_by('-codigo_bip')
    serializer_class = Iniciativas_inversionSerializer
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend, filters.SearchFilter]

    def get_queryset(self):
        queryset = Iniciativas_inversion.objects.all().order_by('-id')
        ssr = self.request.query_params.get('ssr')
        opt = self.request.query_params.get('opt')
        if ssr and not opt:
            queryset = queryset.filter(Q(codigo_id_ssr_activa=ssr)|Q(codigo_id_ssr_proyectado=ssr)).order_by('-id')
        elif ssr and opt == 'a':
            queryset = queryset.filter(codigo_id_ssr_activa=ssr).order_by('-id')
        elif ssr and opt == 'p':
            queryset = queryset.filter(codigo_id_ssr_proyectado=ssr).order_by('-id')  
        return queryset



def getNewSSR(request):
    response = dict()
    new_ssr = ''
    last_ssr_proy = ''
    last_ssr_iden = ''
    last_ssr = ''
    number_part = ''

    last_ssr_proy = Proyecto.objects.all().order_by('-codigo_id_ssr_proyectada').first()
    last_ssr_iden = Identificacion.objects.all().order_by('-codigo_ssr').first()

    if(not last_ssr_proy and not last_ssr_iden):
        new_ssr = 'SSR10001'
    elif last_ssr_proy and not last_ssr_iden:
        last_ssr = last_ssr_proy.codigo_id_ssr_proyectada
        number_part = int(new_ssr[3:len(last_ssr)])
        new_ssr = 'SSR'+str(number_part + 1)
    elif last_ssr_iden and not last_ssr_proy:
        last_ssr = last_ssr_iden.codigo_ssr
        number_part = int(new_ssr[3:len(last_ssr)])
        new_ssr = 'SSR'+str(number_part + 1)
    else:
        last_ssr_p = last_ssr_proy.codigo_id_ssr_proyectada
        last_ssr_i = last_ssr_iden.codigo_ssr

        iden_number = int(last_ssr_p[3:len(last_ssr_p)])
        proy_number = int(last_ssr_i[3:len(last_ssr_i)])

        if iden_number == proy_number or iden_number > proy_number:
            new_ssr = 'SSR'+str(iden_number+1)
        else:
            new_ssr = 'SSR'+str(proy_number+1)

    response = {'new_ssr': new_ssr, 'last_ide': last_ssr_iden.codigo_ssr, 'last_proy': last_ssr_proy.codigo_id_ssr_proyectada}
    return JsonResponse(response)


def getNewIDs(request):
    ssr_code = request.GET.get('ssr','')
    adm = Administracion.objects.filter(codigo_id_ssr_admin=ssr_code).order_by('-id').first()
    pa = Poblacion_atendida.objects.filter(codigo_id_ssr_pob_atendida = ssr_code).order_by('-id').first()

    response = {
            'adm_id': adm.id,
            'pa_id': pa.id
    }
    return JsonResponse(response)

def status_regs(request):
    response = dict()
    list_proy = Proyecto.objects.all().values_list('codigo_id_ssr_proyectada', flat=True)
    list_iden = Identificacion.objects.all().values_list('codigo_ssr', flat=True)

    list_ssr = list(set(list_proy).union(list_iden))
    intersection_ssr = list(set(list_proy).intersection(list_iden))

    response = {
        'cant_proy': len(list_proy),
        'cant_iden' : len(list_iden),
        'cant_total': len(list_ssr),
        'list_ssr': sorted(list_ssr, reverse=True),
        'intersection_ssr': sorted(intersection_ssr, reverse=True)
    }
    return JsonResponse(response)


def getListRegs(request):
    response = dict({'cant_iden': 0, 'cant_proy':0, 'detalle_iden': list(), 'detalle_proy': list()})
    idenset = Identificacion.objects.all().values('codigo_ssr','nombre_sistema', 'tipo_ssr','rut').order_by('-codigo_ssr')

    adminset = Administracion.objects.all().select_related('identificacion')
    pobset = Poblacion_atendida.objects.all().select_related('identificacion')
    localset = Localizacion.objects.all().select_related('identificacion')
    proyset = Proyecto.objects.all().order_by('-codigo_id_ssr_proyectada')

    response['cant_iden'] = str(len(idenset))
    response['cant_proy'] = str(len(proyset))
    response['detalle_proy'] = list(proyset.values('id', 'codigo_id_ssr_proyectada','nombre_sistema', 'fuente_financiacion', 'monto','año_inversion', 'numero_arranques','numero_beneficiarios', 'detalle', 'etapa_diseño', 'fecha_inicio_diseño', 'etapa_ejecucion', 'fecha_inicio_ejecucion'))
	

    for item in idenset:
        admin = adminset.filter(codigo_id_ssr_admin = item['codigo_ssr']).values('codigo_id_ssr_admin','situacion_administracion', 'tipo_operador', 'tipo_fondo_financiamiento')
        pobat = pobset.filter(codigo_id_ssr_pob_atendida = item['codigo_ssr']).values()
        proy = proyset.filter(codigo_id_ssr_proyectada = item['codigo_ssr']).values()
        loc = localset.filter(codigo_id_ssr_localiz = item['codigo_ssr']).values()


        response['detalle_iden'].append({
            'codigo_ssr': item['codigo_ssr'],
            'nombre_sistema': item['nombre_sistema'],
            'tipo_ssr': item['tipo_ssr'],
            'rut': item['rut'],
            'administracion':{
                'situacion': admin[0]['situacion_administracion'], 'tipo_operador': admin[0]['tipo_operador'], 'tipo_fondo_financiamiento': admin[0]['tipo_fondo_financiamiento']
            } if len(admin) > 0 else None,
            'pob_atendida':{
                'n_arranques': pobat[0]['numero_arranques'], 'n_beneficiarios': pobat[0]['numero_habitantes_abastecidos']
            } if len(pobat)>0 else None,
            'proy': str(1) if len(proy) > 0  else None,
            'localizacion':{ 'localidad': loc[0]['localidad']
            } if len(loc) > 0 else {'localizacion':{ 'localidad': None }}
        })
    
    return JsonResponse(response, safe=False)


def getStatusTables(request):
    ssr_code = request.GET.get('ssr','')
    response = dict()
	
    if not ssr_code:
        return HttpResponse('Código SSR requerido.',content_type='text/plain')

    admin = Administracion.objects.filter(codigo_id_ssr_admin=ssr_code).count()
    pobat = Poblacion_atendida.objects.filter(codigo_id_ssr_pob_atendida=ssr_code).count()
    loc = Localizacion.objects.filter(codigo_id_ssr_localiz=ssr_code).count()
    da = Derechos_agua.objects.filter(codigo_id_ssr_da=ssr_code).count()
    cap = Captacion.objects.filter(codigo_id_ssr_captac=ssr_code).count()
    alm = Almacenamiento.objects.filter(codigo_id_ssr_almac=ssr_code).count()
    red = Redes.objects.filter(codigo_id_ssr_red=ssr_code).count()
    pta = Ptas.objects.filter(ptas_ssr=ssr_code).count()
    inv_a = Iniciativas_inversion.objects.filter(codigo_id_ssr_activa=ssr_code).count()
    inv_p = Iniciativas_inversion.objects.filter(codigo_id_ssr_proyectado=ssr_code).count()

	
    response = {
                'adm': admin,
                'pa':  pobat,
                'loc': loc,
                'da': da,
                'cap': cap,
                'alm': alm,
                'red': red,
                'pta': pta,
                'inv_a': inv_a,
                'inv_p': inv_p
            }
    return JsonResponse(response)


@csrf_exempt
def saveGeomKML(request):
    if request.method == 'POST' and request.FILES.get('geometria_ssr'):
        file  = request.FILES['geometria_ssr']
        pk_model = request.POST['id']
        model = request.POST['model']

        # Guarda el archivo .shp en el directorio media
        nombre_archivo = default_storage.save(file.name, file)
        ruta_archivo = os.path.join(settings.MEDIA_ROOT, nombre_archivo)

        with open(ruta_archivo, 'r') as kml_file:
            kml_data = kml_file.read()

        # Extrae la geometría del archivo KML
        root = ET.fromstring(kml_data)
        namespace = {"kml": "http://www.opengis.net/kml/2.2"}
        placemark = root.find(".//kml:Placemark", namespace)

        if placemark is not None:
            point = placemark.find(".//kml:Point", namespace)
            if point is not None:
                coordinates = point.find(".//kml:coordinates", namespace).text.strip().split(',')
                lon, lat = map(float, coordinates)

                if (lon > -180 or lon < 180) and (lat > -90 or lat < 90):
                    geom_4623 = GEOSGeometry(f'POINT({lon} {lat})', srid=4623)
                    geom_31978 = geom_4623.transform(31978, clone=True)

                    lon, lat = geom_31978.coords

                # Crea un objeto Point de Django
                geometria_ssr = Point(lon, lat, srid=31978)
                try:
                    if model == 'proyecto':
                        Proyecto.objects.filter(id=pk_model).update(geometria_ssr=geometria_ssr)
                    if model == 'identificacion':
                        Identificacion.objects.filter(codigo_ssr=pk_model).update(geometria_ssr=geometria_ssr)

                        if Administracion.objects.filter(codigo_id_ssr_admin=pk_model).count() > 0:
                            Administracion.objects.filter(codigo_id_ssr_admin=pk_model).update(geometria_ssr=geometria_ssr)

                        if Poblacion_atendida.objects.filter(codigo_id_ssr_pob_atendida=pk_model).count() > 0:
                            Poblacion_atendida.objects.filter(codigo_id_ssr_pob_atendida=pk_model).update(geometria_ssr=geometria_ssr)

                        if Localizacion.objects.filter(codigo_id_ssr_localiz=pk_model).count() > 0:
                            Localizacion.objects.filter(codigo_id_ssr_localiz=pk_model).update(geometria_ssr=geometria_ssr)


                    if model == 'derechos_agua':
                        Derechos_agua.objects.filter(codigo_id_ssr_da=pk_model).update(geometria_derechos_aguas=geometria_ssr)
                    if model == 'captacion':
                        Captacion.objects.filter(codigo_id_ssr_captac=pk_model).update(geometria_captacion=geometria_ssr)
                    if model == 'almacenamiento':
                        Almacenamiento.objects.filter(codigo_id_ssr_almac=pk_model).update(geometria_almacenamiento=geometria_ssr)
                    if model == 'ptas':
                        Ptas.objects.filter(ptas_ssr=pk_model).update(geometria_ptas=geometria_ssr)
                    if model == 'inversion':
                        Iniciativas_inversion.objects.filter(codigo_id_ssr_activa=pk_model).update(geometria_ssr_inversion=geometria_ssr)

                    
                    if model == 'proy_funcionamiento':
                        Proyecto.objects.filter(id=pk_model).update(geometria_ssr=geometria_ssr)
                        obj_proy = Proyecto.objects.get(id=pk_model)

                        if Identificacion.objects.filter(codigo_ssr=obj_proy.codigo_id_ssr_proyectada).count() > 0:
                            Identificacion.objects.filter(codigo_ssr=obj_proy.codigo_id_ssr_proyectada).update(geometria_ssr=geometria_ssr)

                        if Administracion.objects.filter(codigo_id_ssr_admin=obj_proy.codigo_id_ssr_proyectada).count() > 0:
                            Administracion.objects.filter(codigo_id_ssr_admin=obj_proy.codigo_id_ssr_proyectada).update(geometria_ssr=geometria_ssr)

                        if Poblacion_atendida.objects.filter(codigo_id_ssr_pob_atendida=obj_proy.codigo_id_ssr_proyectada).count() > 0:
                            Poblacion_atendida.objects.filter(codigo_id_ssr_pob_atendida=obj_proy.codigo_id_ssr_proyectada).update(geometria_ssr=geometria_ssr)

                        if Localizacion.objects.filter(codigo_id_ssr_localiz=obj_proy.codigo_id_ssr_proyectada).count() > 0:
                            Localizacion.objects.filter(codigo_id_ssr_localiz=obj_proy.codigo_id_ssr_proyectada).update(geometria_ssr=geometria_ssr)



                except Exception as e:
                    return JsonResponse({
                        'status': 'error',
                        'message': f'Error: {str(e)}'
                    }, status=500)
                    #return JsonResponse({'status': 'error', 'message': 'Error en actualización de geometria', 'model': model}, status=400)

                else:
                    if settings.MEDIA_ROOT in ruta_archivo:
                        default_storage.delete(ruta_archivo)

                    return JsonResponse({'status': 'success', 'message': 'kml saved', 'geom': str(geometria_ssr), 'model': model}, status=200)
        return JsonResponse({'status': 'error', 'message': 'Estructura inválida de archivo KML. Se debe ingresar estructura POINT'}, status=400)

    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)




@csrf_exempt
def saveGeomZIP(request):
    if request.method == 'POST' and request.FILES.get('geometria_ssr'):
        geometria_ssr_file  = request.FILES['geometria_ssr']
        pk_model = request.POST['id']
        model = request.POST['model']

        geometria = None
        geom_tipo = None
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


        shp_file = None
        gpx_file = None
        for file_name in os.listdir(directorio_destino):
            if file_name.lower().endswith('.shp'):
                shp_file = os.path.join(directorio_destino, file_name)
                break
            #if file_name.lower().endswith('.gpx'):
            #    gpx_file = os.path.join(directorio_destino, file_name)
            #    break

        if shp_file:
            gdf = gpd.read_file(shp_file)
            #print(gdf.head())
            gdf.set_crs(epsg=31978, inplace=True)
            geometria = gdf.geometry[0]  # Extraer la primera geometría del GeoDataFrame            
            geom_tipo = 'shp loading'
            geometria_ssr = Point(geometria.x,geometria.y, srid=31978)


        elif gpx_file:
            gdf = gpd.read_file(gpx_file)
            lon = float(gdf.geometry[0].x)
            lat = float(gdf.geometry[0].y)

            geometria = gdf.geometry[0]
            geom_tipo = 'gpx loading'
            
            if (lon > -180 or lon < 180) and (lat > -90 or lat < 90):
                geom_4623 = GEOSGeometry(f'POINT({lon} {lat})', srid=4623)
                geom_31978 = geom_4623.transform(31978, clone=True)

                lon, lat = geom_31978.coords

            # Crea un objeto Point de Django
            geometria_ssr = Point(lon, lat, srid=31978)
            geometria = geometria_ssr

        
        if shp_file or gpx_file:
            try:
                if model == 'proyecto':
                    Proyecto.objects.filter(id=pk_model).update(geometria_ssr=geometria_ssr)

                if model == 'identificacion':
                        Identificacion.objects.filter(codigo_ssr=pk_model).update(geometria_ssr=geometria_ssr)

                        if Administracion.objects.filter(codigo_id_ssr_admin=pk_model).count() > 0:
                            Administracion.objects.filter(codigo_id_ssr_admin=pk_model).update(geometria_ssr=geometria_ssr)

                        if Poblacion_atendida.objects.filter(codigo_id_ssr_pob_atendida=pk_model).count() > 0:
                            Poblacion_atendida.objects.filter(codigo_id_ssr_pob_atendida=pk_model).update(geometria_ssr=geometria_ssr)

                        if Localizacion.objects.filter(codigo_id_ssr_localiz=pk_model).count() > 0:
                            Localizacion.objects.filter(codigo_id_ssr_localiz=pk_model).update(geometria_ssr=geometria_ssr)

                if model == 'derechos_agua':
                    Derechos_agua.objects.filter(codigo_id_ssr_da=pk_model).update(geometria_derechos_aguas=geometria_ssr)
                if model == 'captacion':
                    Captacion.objects.filter(codigo_id_ssr_captac=pk_model).update(geometria_captacion=geometria_ssr)
                if model == 'almacenamiento':
                    Almacenamiento.objects.filter(codigo_id_ssr_almac=pk_model).update(geometria_almacenamiento=geometria_ssr)
                if model == 'ptas':
                    Ptas.objects.filter(ptas_ssr=pk_model).update(geometria_ptas=geometria_ssr)
                if model == 'inversion':
                    Iniciativas_inversion.objects.filter(codigo_id_ssr_activa=pk_model).update(geometria_ssr_inversion=geometria_ssr)

                if model == 'proy_funcionamiento':
                    Proyecto.objects.filter(id=pk_model).update(geometria_ssr=geometria_ssr)
                    obj_proy = Proyecto.objects.get(id=pk_model)

                    if Identificacion.objects.filter(codigo_ssr=obj_proy.codigo_id_ssr_proyectada).count() > 0:
                        Identificacion.objects.filter(codigo_ssr=obj_proy.codigo_id_ssr_proyectada).update(geometria_ssr=geometria_ssr)

                    if Administracion.objects.filter(codigo_id_ssr_admin=obj_proy.codigo_id_ssr_proyectada).count() > 0:
                        Administracion.objects.filter(codigo_id_ssr_admin=obj_proy.codigo_id_ssr_proyectada).update(geometria_ssr=geometria_ssr)

                    if Poblacion_atendida.objects.filter(codigo_id_ssr_pob_atendida=obj_proy.codigo_id_ssr_proyectada).count() > 0:
                        Poblacion_atendida.objects.filter(codigo_id_ssr_pob_atendida=obj_proy.codigo_id_ssr_proyectada).update(geometria_ssr=geometria_ssr)

                    if Localizacion.objects.filter(codigo_id_ssr_localiz=obj_proy.codigo_id_ssr_proyectada).count() > 0:
                        Localizacion.objects.filter(codigo_id_ssr_localiz=obj_proy.codigo_id_ssr_proyectada).update(geometria_ssr=geometria_ssr)


            except Exception as e:
                return JsonResponse({'status': 'error', 'message': 'Error en actualización de geometria', 'model': model}, status=400)

            else:
                #Delete .zip
                if settings.MEDIA_ROOT in file_path:
                    default_storage.delete(file_path)

                #Delete files
                if settings.MEDIA_ROOT in directorio_destino:
                    shutil.rmtree(directorio_destino)

                return JsonResponse({'status': 'success', 'message': geom_tipo, 'geom': str(geometria), 'model': model}, status=200)

        return JsonResponse({'status': 'error', 'message': 'Archivo no encontrado'}, status=400)
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)


@csrf_exempt
def saveGeomGPX(request):
    if request.method == 'POST' and request.FILES.get('geometria_ssr'):
        file  = request.FILES['geometria_ssr']
        pk_model = request.POST['id']
        model = request.POST['model']

        # Guarda el archivo .gpx en el directorio media
        nombre_archivo = default_storage.save(file.name, file)
        gpx_file = os.path.join(settings.MEDIA_ROOT, nombre_archivo)

        if gpx_file:
            gdf = gpd.read_file(gpx_file)
            lon = float(gdf.geometry[0].x)
            lat = float(gdf.geometry[0].y)

            geometria = gdf.geometry[0]
            

            if (lon > -180 or lon < 180) and (lat > -90 or lat < 90):
                geom_4623 = GEOSGeometry(f'POINT({lon} {lat})', srid=4623)
                geom_31978 = geom_4623.transform(31978, clone=True)

                lon, lat = geom_31978.coords

            # Crea un objeto Point de Django
            geometria_ssr = Point(lon, lat, srid=31978)
            geometria = geometria_ssr

            try:
                if model == 'proyecto':
                    Proyecto.objects.filter(id=pk_model).update(geometria_ssr=geometria_ssr)

                if model == 'identificacion':
                        Identificacion.objects.filter(codigo_ssr=pk_model).update(geometria_ssr=geometria_ssr)

                        if Administracion.objects.filter(codigo_id_ssr_admin=pk_model).count() > 0:
                            Administracion.objects.filter(codigo_id_ssr_admin=pk_model).update(geometria_ssr=geometria_ssr)

                        if Poblacion_atendida.objects.filter(codigo_id_ssr_pob_atendida=pk_model).count() > 0:
                            Poblacion_atendida.objects.filter(codigo_id_ssr_pob_atendida=pk_model).update(geometria_ssr=geometria_ssr)

                        if Localizacion.objects.filter(codigo_id_ssr_localiz=pk_model).count() > 0:
                            Localizacion.objects.filter(codigo_id_ssr_localiz=pk_model).update(geometria_ssr=geometria_ssr)

                if model == 'derechos_agua':
                    Derechos_agua.objects.filter(codigo_id_ssr_da=pk_model).update(geometria_derechos_aguas=geometria_ssr)
                if model == 'captacion':
                    Captacion.objects.filter(codigo_id_ssr_captac=pk_model).update(geometria_captacion=geometria_ssr)
                if model == 'almacenamiento':
                    Almacenamiento.objects.filter(codigo_id_ssr_almac=pk_model).update(geometria_almacenamiento=geometria_ssr)
                if model == 'ptas':
                    Ptas.objects.filter(ptas_ssr=pk_model).update(geometria_ptas=geometria_ssr)
                if model == 'inversion':
                    Iniciativas_inversion.objects.filter(codigo_id_ssr_activa=pk_model).update(geometria_ssr_inversion=geometria_ssr)

                if model == 'proy_funcionamiento':
                    Proyecto.objects.filter(id=pk_model).update(geometria_ssr=geometria_ssr)
                    obj_proy = Proyecto.objects.get(id=pk_model)

                    if Identificacion.objects.filter(codigo_ssr=obj_proy.codigo_id_ssr_proyectada).count() > 0:
                        Identificacion.objects.filter(codigo_ssr=obj_proy.codigo_id_ssr_proyectada).update(geometria_ssr=geometria_ssr)

                    if Administracion.objects.filter(codigo_id_ssr_admin=obj_proy.codigo_id_ssr_proyectada).count() > 0:
                        Administracion.objects.filter(codigo_id_ssr_admin=obj_proy.codigo_id_ssr_proyectada).update(geometria_ssr=geometria_ssr)

                    if Poblacion_atendida.objects.filter(codigo_id_ssr_pob_atendida=obj_proy.codigo_id_ssr_proyectada).count() > 0:
                        Poblacion_atendida.objects.filter(codigo_id_ssr_pob_atendida=obj_proy.codigo_id_ssr_proyectada).update(geometria_ssr=geometria_ssr)

                    if Localizacion.objects.filter(codigo_id_ssr_localiz=obj_proy.codigo_id_ssr_proyectada).count() > 0:
                        Localizacion.objects.filter(codigo_id_ssr_localiz=obj_proy.codigo_id_ssr_proyectada).update(geometria_ssr=geometria_ssr)

            except Exception as e:
                return JsonResponse({
                        'status': 'error',
                        'message': f'Error: {str(e)}'
                    }, status=500)
                #return JsonResponse({'status': 'error', 'message': 'Error en actualización de geometria', 'model': model}, status=400)

            else:
                if settings.MEDIA_ROOT in gpx_file:
                    default_storage.delete(gpx_file)

                return JsonResponse({'status': 'success', 'message': 'gpx saved', 'geom': str(geometria_ssr), 'model': model}, status=200)

        return JsonResponse({'status': 'error', 'message': 'Archivo no encontrado'}, status=400)
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)



def updateDatoHeredadoInv(request):
    tabla_origen = request.GET.get('tabla_origen', '')
    datos = request.GET.getlist('dato', [])
    pk = request.GET.get('pk', '')
    pk_p = request.GET.get('pk_p','')
    filter_args = {}
    update_args = {}
    obj_tabla = {}
    
    if not pk and not tabla_origen and len(datos) == 0:
        return HttpResponse("Las variables pk, tabla origen y datos son requeridas", content_type="text/plain")
    
    
    if tabla_origen == 'iniciativas_inversion':
        obj_tabla = Iniciativas_inversion.objects.get(pk=pk)
        
        try:
            if len(datos) == 1 and datos[0] == 'proy_geom':
                obj_proy = Proyecto.objects.get(pk=pk_p)
                obj_tabla.geometria_ssr_inversion = obj_proy.geometria_ssr               
            elif len(datos) == 1 and datos[0] == 'iden_geom':
                obj_iden = Identificacion.objects.get(codigo_ssr=pk_p)
                obj_tabla.geometria_ssr_inversion = obj_iden.geometria_ssr
            obj_tabla.save()
        
        except:
            return JsonResponse({'status': 'error', 'code': Response_status.HTTP_400_BAD_REQUEST, 'message': 'Error en actualizar geometria'})
        else:
            return JsonResponse({'status': 'success', 'code': Response_status.HTTP_200_OK, 'message': 'Geometría actualizada!'})    

    #if tabla_origen == 'proyecto':
    #    obj_tabla = Proyecto.objects.get(pk=pk)
    #    filter_args = {'codigo_id_ssr_proyectado': obj_tabla.codigo_id_ssr_proyectada}
    #    
    #    for dato in datos:         
    #        if dato == 'geometria':
    #            update_args['geometria_ssr_inversion'] = obj_tabla.geometria_ssr
    #        elif dato == 'etapa':
    #            update_args['etapa_inversion_proyectado'] = obj_tabla.etapa_diseño
    #        elif dato == 'nombre':
    #            update_args['nombre_sistema_proyectado'] = obj_tabla.nombre_sistema 
    #
    #if tabla_origen == 'identificacion':
    #    obj_tabla = Identificacion.objects.get(codigo_ssr=pk)
    #    filter_args = {'codigo_id_ssr_activa': obj_tabla.codigo_ssr}
    #    
    #    for dato in datos:         
    #        if dato == 'geometria':
    #            update_args['geometria_ssr_inversion'] = obj_tabla.geometria_ssr            
    #        elif dato == 'nombre':
    #            update_args['nombre_sistema_activo'] = obj_tabla.nombre_sistema 
        
    
    try:    
        update_data = Iniciativas_inversion.objects.filter(**filter_args).update(**update_args)
        return JsonResponse({'status': 'success', 'code': Response_status.HTTP_200_OK, 'message': 'Datos heredados actualizados!', 'pcount': update_data})
    except:
        return JsonResponse({'status': 'error', 'code': Response_status.HTTP_400_BAD_REQUEST, 'message': 'Error en actualizar datos heredados'})


