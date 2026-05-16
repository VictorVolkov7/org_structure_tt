from datetime import date
from typing import Optional, List, Dict, Any

from django.db.models import QuerySet
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from .models import Department, Employee


class DepartmentCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new department."""
    name = serializers.CharField(
        max_length=200,
        trim_whitespace=True,
        error_messages={
            'required': _('Department name is required.'),
            'blank': _('Department name cannot be empty.'),
            'null': _('Department name cannot be null.'),
            'max_length': _('Department name cannot exceed 200 characters.'),
        }
    )
    parent_id = serializers.PrimaryKeyRelatedField(
        source='parent',
        queryset=Department.objects.all(),
        required=False,
        allow_null=True,
        default=None,
        error_messages={
            'does_not_exist': _('Parent department does not exist.'),
            'incorrect_type': _('Parent department id must be an integer.'),
        }
    )

    class Meta:
        model = Department
        fields = ['id', 'name', 'parent_id']
        read_only_fields = ['id']

    def validate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Checks that a department with the same name does not exist at the same level.

        Args:
            data: Dictionary of department field values to validate.
        Returns:
            data: Validated data.
        """
        parent: Optional[Department] = data.get('parent')
        name: Optional[str] = data.get('name')

        if Department.objects.filter(parent=parent, name=name).exists():
            raise serializers.ValidationError(
                _('Department with name "{name}" already exists at this level.').format(name=name)
            )

        return data


class EmployeeCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating a new employee."""
    full_name = serializers.CharField(
        max_length=200,
        trim_whitespace=True,
        error_messages={
            'required': _('Full name is required.'),
            'blank': _('Full name cannot be empty.'),
            'null': _('Full name cannot be null.'),
            'max_length': _('Full name cannot exceed 200 characters.'),
        }
    )
    position = serializers.CharField(
        max_length=200,
        trim_whitespace=True,
        error_messages={
            'required': _('Position is required.'),
            'blank': _('Position cannot be empty.'),
            'null': _('Position cannot be null.'),
            'max_length': _('Position cannot exceed 200 characters.'),
        }
    )

    class Meta:
        model = Employee
        fields = ['id', 'full_name', 'position', 'hired_at']
        read_only_fields = ['id']

    @staticmethod
    def validate_hired_at(value: Optional[date]) -> Optional[date]:
        """
        Check that hired date is not in the future.

        Args:
            value: Hired at field values to validate.
        Returns:
            value: Validated date.
        """
        if value and value > date.today():
            raise serializers.ValidationError(_('Hired date cannot be in the future.'))
        return value


class EmployeeSerializer(serializers.ModelSerializer):
    """Serializer for employees."""

    class Meta:
        model = Employee
        fields = ['id', 'full_name', 'position', 'hired_at', 'created_at']


class DepartmentSerializer(serializers.ModelSerializer):
    """Serializer for retrieving a department with its employees and children."""
    employees = serializers.SerializerMethodField()
    children = serializers.SerializerMethodField()

    class Meta:
        model = Department
        fields = ['id', 'name', 'parent', 'employees', 'children']

    def get_employees(self, obj: Department) -> List[Dict[str, Any]]:
        """
        Get serialized employees for the department.

        Args:
            obj: Department instance to get employees for.
        Returns:
            List of serialized employee objects, or empty list if employees
            should not be included in the response.
        """
        if not self.context.get('include_employees', True):
            return []

        employees = getattr(obj, '_prefetched_employees', obj.employees.all())

        if isinstance(employees, QuerySet):
            employees = employees.order_by('created_at', 'full_name')

        return EmployeeSerializer(employees, many=True).data

    def get_children(self, obj: Department) -> List[Dict[str, Any]]:
        """
        Get serialized child departments recursively up to specified depth.

        Args:
            obj: Department instance to get children for.
        Returns:
            List of serialized child department objects, respecting the depth limit.
            Returns empty list if current depth exceeds maximum depth.
        """
        depth: int = self.context.get('depth', 1)
        current_level: int = self.context.get('current_level', 1)

        if current_level >= depth:
            return []

        tree: Dict[Optional[int], List[Department]] = self.context.get('tree', {})
        children: List[Department] = tree.get(obj.id, [])

        if not children:
            return []

        return DepartmentSerializer(
            children,
            many=True,
            context={
                'depth': depth,
                'current_level': current_level + 1,
                'include_employees': self.context.get('include_employees', True),
                'tree': tree
            }
        ).data


class DepartmentUpdateSerializer(DepartmentCreateSerializer):
    """Serializer for updating a department."""

    class Meta(DepartmentCreateSerializer.Meta):
        fields = ['name', 'parent_id']

    def validate(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate department update operations including cycle prevention and name uniqueness.

        Performs three validation checks:
        1. Prevents a department from being its own parent (self-parenting).
        2. Prevents moving a department into its own subtree (circular reference).
        3. Ensures department name is unique among siblings at the same parent level.

        Args:
            data: Dictionary containing update data with optional 'name' and 'parent' fields.
        Returns:
            Validated data dictionary unchanged if all checks pass.
        """
        instance: Department = self.instance

        parent: Optional[Department] = data.get('parent', instance.parent)
        name = data.get('name', instance.name)

        if parent == instance:
            raise serializers.ValidationError({'parent_id': _('Department cannot be parent of itself.')})

        if parent and instance.get_descendants().filter(id=parent.id).exists():
            raise serializers.ValidationError({'parent_id': _('Cannot move department inside its subtree.')})

        if Department.objects.filter(parent=parent, name=name).exclude(id=instance.id).exists():
            raise serializers.ValidationError({'name': _('Department with this name already exists at this level.')})

        return data
