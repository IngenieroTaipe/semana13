# core/serializers.py
from rest_framework import serializers
from .models import Project, Task
from django.utils import timezone

class TaskSerializer(serializers.HyperlinkedModelSerializer):
    # Restricción: Campo calculado Read-Only dinámico mediante SerializerMethodField
    is_overdue = serializers.SerializerMethodField()

    class Meta:
        model = Task
        # Restricción técnica: Declarar 'fields' explícitamente. 'url' genera el hipervínculo HATEOAS
        fields = ['url', 'id', 'project', 'title', 'status', 'due_date', 'is_overdue']
        read_only_fields = ['id', 'is_overdue']

    def get_is_overdue(self, obj) -> bool:
        # Lógica de negocio para verificar si la tarea está atrasada
        return obj.due_date < timezone.now().date() and obj.status != 'DONE'


class ProjectSerializer(serializers.HyperlinkedModelSerializer):
    # HATEOAS anidado: En vez de IDs de tareas, devolvemos una lista de links URL a sus detalles
    tasks = serializers.HyperlinkedRelatedField(
        many=True,
        read_only=True,
        view_name='task-detail' # Nombre generado automáticamente por el router
    )
    # Ejemplo de ReadOnlyField
    owner_username = serializers.ReadOnlyField(source='owner.username')

    class Meta:
        model = Project
        fields = ['url', 'id', 'name', 'description', 'created_at', 'owner_username', 'tasks']
        read_only_fields = ['id', 'created_at', 'owner_username']

    # Restricción: Validación lógica a nivel cruzado de campos (validate())
    def validate(self, attrs):
        name = attrs.get('name', '')
        if "prohibido" in name.lower():
            raise serializers.ValidationError({"name": "El nombre del proyecto infringe las políticas de contenido."})
        return attrs