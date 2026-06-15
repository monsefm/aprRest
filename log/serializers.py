from log.models import  *
from rest_framework import serializers


class Historial_CambiosSerializer(serializers.ModelSerializer):
    class Meta:
        model = Historial_Cambios
        fields = '__all__'


