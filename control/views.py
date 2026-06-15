from django.shortcuts import render, redirect
from control.models import *
from rest_framework import viewsets, filters, generics
from control.serializers import *
import django_filters.rest_framework
from rest_framework import permissions
from rest_framework.permissions import IsAuthenticated
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework import status as Response_status
from rest_framework.response import Response
from django.db.models import Q
from django.contrib.auth import authenticate
from django.http import HttpResponsePermanentRedirect
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.contrib.auth import authenticate
from django.utils.encoding import smart_str, smart_bytes, DjangoUnicodeDecodeError
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.contrib.sites.shortcuts import get_current_site
from django.urls import reverse
from django.conf import settings
from django.template import loader
from django.core.mail import EmailMessage
from django.contrib import messages
from django.http import JsonResponse
from choices import *
from django.db import connection

# Create your views here.
#New permission for allow post
class IsPostOrIsAuthenticated(permissions.BasePermission):
    def has_permission(self, request, view):
        # allow all POST requests
        if request.method == 'POST':
            return True
        return request.user and request.user.is_authenticated

#Redirect function
class CustomRedirect(HttpResponsePermanentRedirect):
    allowed_schemes = [os.environ.get('APP_SCHEME'), 'http', 'https']

class UsuarioViewSet(viewsets.ModelViewSet):
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,)
    queryset = Usuario.objects.all()
    serializer_class = UsuarioSerializer
    filter_backends = [django_filters.rest_framework.DjangoFilterBackend, filters.SearchFilter]


class LoginViewSet(TokenObtainPairView):
    serializer_class = LoginSerializer

    def post(self, request, *args, **kwargs):
        username = request.data.get('username','')
        password = request.data.get('password','')

        if username and password:
            cast_username = username.upper()
            validate_user = Usuario.objects.filter(Q(username = cast_username)|Q(email = cast_username)|Q(username=username)).first()

            if validate_user:
                if validate_user.check_password(password):
                    user = authenticate(
                    username=username,
                    password=password
                    )
                    if user:
                        login_serializer = self.serializer_class(data=request.data)
                        if login_serializer.is_valid():
                            user_serializer = UsuarioSerializer(user)
                            usuario = Usuario.objects.get(id=user_serializer.data['id'])
                            
                            try:
                                with connection.cursor() as cursor:
                                    cursor.execute(
                                        "INSERT INTO historial_cambios (fecha, usuario, tipo_operacion, esquema, "
                                        "tabla_modificada, registro_modificado, columna_modificada, valor_anterior, valor_nuevo) "
                                        "VALUES (now(), %s, %s, %s, %s, %s, %s, %s, %s) RETURNING id;",
                                        ['postgres', 'LOGIN','public', 'usuario',usuario.id,'username','',usuario.username]
                                    )
                                    nueva_instancia_id = cursor.fetchone()[0]
                            except IntegrityError as e:
                                # Manejar la excepción de integridad si es necesario
                                return Response({'message': 'Error en la inserción: {}'.format(str(e))},
                                                status=Response_status.HTTP_500_INTERNAL_SERVER_ERROR)

                            return Response({
                                'access': login_serializer.validated_data.get('access'),
                                'refresh': login_serializer.validated_data.get('refresh'),
                                'user': {'id': usuario.id, 'username': usuario.username, 'password': usuario.password, 'email': usuario.email, 'institucion': usuario.institucion, 'perfil': usuario.perfil,'codigo_municipio': usuario.codigo_municipio, 'municipio': usuario.municipio, 'primer_acceso': usuario.primer_acceso  },
                                'message': 'success'
                            }, status=Response_status.HTTP_200_OK)
                        return Response({'message': login_serializer.errors}, status=Response_status.HTTP_400_BAD_REQUEST)
                    return Response({'message': "Las credenciales no son válidas"}, status=Response_status.HTTP_400_BAD_REQUEST)
                else:
                    return Response({'message': 'Error en la contraseña'}, status=Response_status.HTTP_400_BAD_REQUEST)

            return Response({'message': 'No existe el usuario'}, status=Response_status.HTTP_404_NOT_FOUND)

        else:
            error_message = 'Error, es obligatorio ingresar usuario y contraseña'
            return Response({'message': error_message}, status=Response_status.HTTP_400_BAD_REQUEST)


class LogoutAPIView(generics.GenericAPIView):
    serializer_class = LogoutSerializer
    permission_classes = (permissions.IsAuthenticated,)

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(status=Response_status.HTTP_204_NO_CONTENT)


class ChangePasswordView(generics.UpdateAPIView):
    serializer_class = ChangePasswordSerializer
    model = Usuario
    permission_classes = (IsAuthenticated,)
    authentication_classes = (JWTAuthentication,)

    def get_object(self, queryset=None):
        obj = self.request.user
        return obj

    def update(self, request, *args, **kwargs):
        self.object = self.get_object()
        serializer = self.get_serializer(data=request.data)

        if serializer.is_valid():
            # Check old password
            if not self.object.check_password(serializer.data.get("old_password")):
                return Response({"old_password": ["Contraseña incorrecta"]}, status=Response_status.HTTP_400_BAD_REQUEST)

            # set_password also hashes the password that the user will get
            self.object.set_password(serializer.data.get("new_password"))
            self.object.save()
            response = {
                'status': 'success',
                'code': Response_status.HTTP_200_OK,
                'message': 'Contraseña actualizada exitosamente'
            }

            return Response(response)
        return Response(serializer.errors, status=Response_status.HTTP_400_BAD_REQUEST)



class ResetPasswordView(generics.GenericAPIView):
    serializer_class = ResetPasswordSerializer

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        username = request.data['username']
        redirect_url = request.data.get('redirect_url', '')

        if serializer.is_valid() and Usuario.objects.filter(username=username).exists():

            user = Usuario.objects.get(username=username)

            email_subject = ''
            email_body = ''
            status = ''
            code =''
            message = ''
            data = dict()

            if user.email and not user.email == '':
                uidb64 = urlsafe_base64_encode(smart_bytes(user.id))
                token = PasswordResetTokenGenerator().make_token(user)
                current_site = get_current_site(request = request).domain
                relativeLink = reverse('reset-password-confirm', kwargs={'uidb64':uidb64, 'token': token})

                absurl = 'http://' + current_site + relativeLink

                data_email = {
                    'title': "Restablecer Contraseña",
                    'link': absurl + "?redirect_url=" + redirect_url,
                    'greeting': '¡Hola ' + user.username + '!',
                    'text': "Has recibido este email, porque solicitaste restablecer la contraseña de tu usuario, de la web Plataforma Municipal.\n\nFavor de presionar el botón para ser redireccionado para escribir una nueva contraseña:",
                    'support_team': settings.SUPPORT_TEAM,
                    'opt': 1,
                }

                email_subject = '[APR] Restablecer contraseña'

                status = 'success'
                code = Response_status.HTTP_200_OK
                message = 'Hemos enviado un email para que puedas restablecer tu contraseña'

                template = loader.get_template('email/email.html')
                email_menssage = template.render(data_email)

                my_email = EmailMessage(email_subject,email_menssage,settings.DEFAULT_FROM_EMAIL,[user.email])
                my_email.content_subtype = 'html'
                my_email.send()

            else:
                email_body = '¡Hola ' + user.username + '!\n \nEl correo ingresado no ha sido encontrado. \n\nFavor de contactarse por email: '+settings.MAIL
                email_subject = '[APR] Email no encontrado'

                status = 'error'
                code = Response_status.HTTP_404_NOT_FOUND
                message = 'Email no encontrado. Favor de contactarse con nosotros por email: ' + settings.MAIL

            response = {
                    'status': status,
                    'code': code,
                    'message': message
            }

            return Response(response)
        return Response(serializer.errors, status=Response_status.HTTP_400_BAD_REQUEST)


class PasswordTokenCheckView_old(generics.GenericAPIView):
    serializer_class = SetNewPasswordSerializer

    def get(self, request, uidb64,token):
        try:
            id = smart_str(urlsafe_base64_decode(uidb64))
            user = Usuario.objects.get(id=int(id))
            if PasswordResetTokenGenerator().check_token(user, token):
                response = {
                    'status': 'success',
                    'code': Response_status.HTTP_200_OK,
                    'message': 'Credentials Valid' ,
                    'data':{'uidf64':uidb64, 'token':token}
                }
                return Response(response)
            else:
                return Response({'error': 'El token no es válido, favor de solicitar uno nuevo'}, status=Response_status.HTTP_401_UNAUTHORIZED)
        except DjangoUnicodeDecodeError as identifier:
            return Response({'error': 'El token no es válido, favor de solicitar uno nuevo'}, status=Response_status.HTTP_401_UNAUTHORIZED)


class PasswordTokenCheckView(generics.GenericAPIView):
    serializer_class = SetNewPasswordSerializer

    def get(self, request, uidb64, token):
        redirect_url = request.GET.get('redirect_url')
        try:
            id = smart_str(urlsafe_base64_decode(uidb64))
            user = Usuario.objects.get(id=int(id))

            if not PasswordResetTokenGenerator().check_token(user, token):
                if len(redirect_url) > 3:
                    return CustomRedirect(redirect_url+'?token_valid=False')
                else:
                    return CustomRedirect(os.environ.get('FRONTEND_URL', '')+'?token_valid=False')

            if redirect_url and len(redirect_url) > 3:
                return CustomRedirect(redirect_url+'?token_valid=True&message=Credentials Valid&uidb64='+uidb64+'&token='+token)
            else:
                return CustomRedirect(os.environ.get('FRONTEND_URL', '')+'?token_valid=False')

        except DjangoUnicodeDecodeError as identifier:
            try:
                if not PasswordResetTokenGenerator().check_token(user):
                    return CustomRedirect(redirect_url+'?token_valid=False')

            except UnboundLocalError as e:
                return Response({'error': 'El token no es válido, favor de solicitar uno nuevo'}, status=status.HTTP_400_BAD_REQUEST)


class SetNewPasswordView(generics.GenericAPIView):
    serializer_class = SetNewPasswordSerializer

    def patch(self, request):
        serializer = self.serializer_class(data=request.data)

        if serializer.is_valid(raise_exception=True):
            id = smart_str(urlsafe_base64_decode(request.data['uidb64']))
            user = Usuario.objects.get(id=int(id))

            response = {
                'status': 'success',
                'code': Response_status.HTTP_200_OK,
                'message': 'Contraseña reseteada exitosamente',
                'profile': user.profile
            }
            return Response(response)
        return Response(serializer.errors, status=Response_status.HTTP_400_BAD_REQUEST)


def get_selects(request):
    choices_data = {
        'tipo_ssr_list': TIPO_SSR,
		'estado_list': TIPO_ESTADO_I,
		'clasificacion_ssr_list': TIPO_CLASIFICACION_SSR,
		'tipologia_list': TIPO_TIPOLOGIA,
        'operador_list': TIPO_OPERADOR,
        'entidad_financiadora_list': TIPO_ENTIDAD_FINANCIADORA,
		'tuicion_list': TIPO_TUICION,
		'tipo_da_list': TIPO_DERECHO,
		'clasificacion_agua_list': TIPO_CLASIFICACION_AGUA,
		'naturaleza_agua_list': TIPO_NATURALEZA,
        'ejercicio_da_list': TIPO_EJERCICIO,
		'provincia_list': PROVINCIA_DA,
		'comuna_list': COMUNA_DA,
        'definicion_da_list': TIPO_DEFINICION_DA,
        'opcion_asignada_list': OPCION_ASIGNADA_DA,
		'tipo_cap_list': TIPO_CAPTACION,
		'tipo_estanque_list': TIPO_ESTANQUE,
		'material_estanque_list': MATERIAL_ESTANQUE,
		'tipo_red_list': TIPO_RED,
		'material_red_list': TIPO_MATERIAL,
		'camino_list': TIPO_CAMINO,
		'propiedad_list': TIPO_PROPIEDAD,
        'etapa_ptas_list': TIPO_ETAPA,
		'estado_ptas_list': TIPO_PTAS_ESTADO,
        'tec_tratamiento_list': TIPO_TECNOLOGIA_TRATAMIENTO
    }
    return JsonResponse(choices_data)

