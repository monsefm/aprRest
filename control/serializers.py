from control.models import  *
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer
from rest_framework_simplejwt.tokens import RefreshToken, TokenError
from django.contrib.auth.tokens import PasswordResetTokenGenerator
from django.utils.encoding import smart_str
from django.utils.http import urlsafe_base64_decode
from rest_framework.exceptions import AuthenticationFailed, NotFound, ValidationError
from django.conf import settings
from django.template import loader
from django.core.mail import EmailMessage
from django.contrib import messages

class UsuarioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Usuario
        fields = ['id','username', 'email', 'password', 'telefono','date_joined', 'perfil','institucion', 'codigo_municipio', 'municipio', 'primer_acceso']

    def create(self, validated_data):
        usuario_obj = Usuario(**validated_data)
        usuario_obj.set_password(validated_data['password'])
        usuario_obj.save()
        return usuario_obj

    def update(self, instance, validated_data):
        old_pass = instance.password
        update_user = super().update(instance,validated_data)

        if old_pass != validated_data['password']:
            update_user.set_password(validated_data['password'])
        update_user.save()
        return update_user


class LoginSerializer(TokenObtainPairSerializer):
    model = Usuario
    pass


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField()
    default_error_message = {
        'bad_token': ('Token is expired or invalid')
    }

    def validate(self, attrs):
        self.token = attrs['refresh']
        return attrs
    def save(self, **kwargs):
        try:
            RefreshToken(self.token).blacklist()
        except TokenError:
            self.fail('bad_token')

class ChangePasswordSerializer(serializers.Serializer):
    model = Usuario
    old_password = serializers.CharField(required=True)
    new_password = serializers.CharField(required=True)


class ResetPasswordSerializer(serializers.Serializer):
    username = serializers.CharField(required=True)
    redirect_url = serializers.CharField(max_length=500, required=False)

    class Meta:
        fields = ['username']


class SetNewPasswordSerializer(serializers.Serializer):
    password = serializers.CharField(required=True, write_only=True)
    token = serializers.CharField(required=True, min_length=1, write_only=True)
    uidb64 = serializers.CharField(required=True, min_length=1, write_only=True)

    class Meta:
        fields = ['password', 'token', 'uidb64']

    def validate(self, attrs):
        try:
            password = attrs.get('password')
            token = attrs.get('token')
            uidb64 = attrs.get('uidb64')

            id = smart_str(urlsafe_base64_decode(uidb64))
            user = Usuario.objects.get(id=int(id))
            if not PasswordResetTokenGenerator().check_token(user, token):
                raise AuthenticationFailed('El link es inválido', 401)

            user.set_password(password)
            user.save()

            data_email = {
                    'title': "¡Contraseña restablecida!",
                    'link': None,
                    'greeting': '¡Hola ' + user.username + '!',
                    'text': 'Tu contraseña ha sido actualizada exitosamente.\nFavor de usar la nueva contraseña para iniciar sesión.',
                    'support_team': settings.SUPPORT_TEAM,
                    'opt': 2,
            }
            template = loader.get_template('email/email.html')
            email_menssage = template.render(data_email)

            my_email = EmailMessage('[APR] Contraseña restablecida',email_menssage,settings.DEFAULT_FROM_EMAIL,[user.email])
            my_email.content_subtype = 'html'
            my_email.send()

            return (user)
        except Exception as e:
            raise AuthenticationFailed('El link es inválido', 401)

        return super().validate(attrs)

