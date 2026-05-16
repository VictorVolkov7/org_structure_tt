from typing import Optional, Any, Dict, List

from django.db import transaction
from django.db.models import Prefetch
from django.db.models.query import QuerySet
from django.utils.translation import gettext_lazy as _
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.generics import CreateAPIView, get_object_or_404, RetrieveUpdateDestroyAPIView
from rest_framework.request import Request
from rest_framework.response import Response

from .models import Department, Employee
from .serializers import (DepartmentCreateSerializer, EmployeeCreateSerializer, DepartmentSerializer,
                          DepartmentUpdateSerializer)
from .validators import validate_depth, validate_include_employees, validate_delete_mode, \
    validate_reassign_to_department_id


class DepartmentCreateView(CreateAPIView):
    """
    API view for creating a new department.

    Accepts POST request with department name and optional parent_id.
    Returns the created department data.
    """
    queryset = Department.objects.all()
    serializer_class = DepartmentCreateSerializer


class DepartmentDetailView(RetrieveUpdateDestroyAPIView):
    """
    API view for retrieving, updating, and deleting a department.

    - GET: Returns department details including employees and children.
    - PATCH: Updates department (e.g., name or parent) with cycle validation.
    - DELETE: Deletes department with cascade or reassign mode.
    """
    queryset = Department.objects.select_related('parent')
    lookup_field = 'id'
    http_method_names = ['get', 'patch', 'delete']

    def get_serializer_class(self):
        if self.request.method == 'PATCH':
            return DepartmentUpdateSerializer
        return DepartmentSerializer

    def retrieve(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """
        Get department with nested children and employees.

        Args:
            request: The HTTP request object.
        Returns:
            response: A success response with department data.
        """
        instance = self.get_object()

        depth_param: Optional[str] = request.query_params.get('depth')
        depth: int = validate_depth(depth_param) if depth_param is not None else 1
        include_employees_param: Optional[str] = request.query_params.get('include_employees')
        if include_employees_param is not None:
            include_employees: bool = validate_include_employees(include_employees_param)
        else:
            include_employees: bool = True

        max_level: int = instance.level + depth - 1
        descendants = (instance
                       .get_descendants(include_self=True)
                       .filter(level__lte=max_level)
                       .order_by('tree_id', 'lft'))

        if include_employees:
            employees_qs: QuerySet[Employee] = Employee.objects.order_by('created_at', 'full_name')
            descendants = descendants.prefetch_related(
                Prefetch('employees', queryset=employees_qs, to_attr='_prefetched_employees')
            )

        tree: Dict[Optional[int], List[Department]] = {}
        for node in descendants:
            parent_id: Optional[int] = node.parent_id
            if parent_id not in tree:
                tree[parent_id] = []
            tree[parent_id].append(node)

        serializer: DepartmentSerializer = DepartmentSerializer(
            instance,
            context={
                'depth': depth,
                'include_employees': include_employees,
                'current_level': 1,
                'tree': tree
            }
        )

        return Response({'department': serializer.data})

    def destroy(self, request: Request, *args: Any, **kwargs: Any) -> Response:
        """
        Delete a department using cascade or reassign mode.

        Query params:
            mode:
                - cascade: delete department with all child departments
                  and employees.
                - reassign: move employees to another department before deletion.

            reassign_to_department_id:
                Required when mode=reassign.
                Target department ID for employee reassignment.

        Validation:
            - mode must be "cascade" or "reassign".
            - reassign_to_department_id is required for reassign mode.
            - employees cannot be reassigned to the same department.
            - employees cannot be reassigned into subtree being deleted.

        Returns:
            HTTP 204 No Content on successful deletion.
        """
        instance: Department = self.get_object()
        mode: Optional[str] = request.query_params.get('mode')
        validate_delete_mode(mode)

        if mode == 'cascade':
            instance.delete()
            return Response(status=status.HTTP_204_NO_CONTENT)

        reassign_to_department_id: Optional[str] = request.query_params.get('reassign_to_department_id')
        reassign_to_department_id: int = validate_reassign_to_department_id(reassign_to_department_id)

        reassign_department: Department = get_object_or_404(Department, id=reassign_to_department_id)

        if reassign_department == instance:
            raise ValidationError(
                {'reassign_to_department_id': _('Cannot reassign employees to the same department.')}
            )

        if instance.get_descendants().filter(id=reassign_department.id).exists():
            raise ValidationError(
                {'reassign_to_department_id': _('Cannot reassign employees into department subtree being deleted.')}
            )

        with transaction.atomic():
            instance.employees.update(department=reassign_department)
            instance.delete()

        return Response(status=status.HTTP_204_NO_CONTENT)


class EmployeeCreateView(CreateAPIView):
    """
    API view for creating a new employee within a department.

    Accepts POST request with full_name, position, and optional hired_at.
    Returns the created employee data.
    """
    queryset = Employee.objects.all()
    serializer_class = EmployeeCreateSerializer

    def perform_create(self, serializer: EmployeeCreateSerializer) -> None:
        """
        Save the new employee with the department from URL.

        Args:
            serializer: The serializer instance.
        """
        department_id: Optional[int] = self.kwargs.get('id')
        department: Department = get_object_or_404(Department, id=department_id)
        serializer.save(department=department)
