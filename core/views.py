from django.shortcuts import render
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Project, Task
from .serializers import ProjectSerializer, TaskSerializer

# Create your views here.
class ProjectViewSet(viewsets.ModelViewSet):
    """
    Mapea automáticamente HTTP a métodos:
    GET -> list/retrieve, POST -> create, PUT/PATCH -> update, DELETE -> destroy
    """
    queryset = Project.objects.all()
    serializer_class = ProjectSerializer
    # Nota técnica: Hereda el permiso 'IsAuthenticated' global definido en settings.py

    # Inyección limpia del usuario autenticado al crear recursos (Thin view)
    def perform_create(self, serializer):
        serializer.save(owner=self.request.user)

    # Restricción técnica: Endpoint personalizado usando @action
    @action(detail=True, methods=['post'], url_path='purge-tasks')
    def purge_tasks(self, request, pk=None):
        """Acción custom que vacía todas las tareas vinculadas a este proyecto."""
        project = self.get_object()
        cantidad, _ = project.tasks.all().delete()
        return Response(
            {"message": f"Se eliminaron {cantidad} tareas del proyecto '{project.name}' exitosamente."},
            status=status.HTTP_200_OK
        )


class TaskViewSet(viewsets.ModelViewSet):
    # Optimización: Usamos select_related para evitar el problema de consultas N+1 en la DB
    queryset = Task.objects.all().select_related('project')
    serializer_class = TaskSerializer
    
    # Los filtros específicos de esta vista se configuran aquí (Fase 4)
    filterset_fields = ['status', 'project']
    search_fields = ['title']
    ordering_fields = ['due_date', 'id']