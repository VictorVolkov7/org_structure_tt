from typing import Optional
from django.utils.translation import gettext_lazy as _
from rest_framework.exceptions import ValidationError


def validate_depth(depth: Optional[str]) -> int:
    """
    Validate depth parameter to be integer between 1 and 5.

    Args:
        depth: Depth value from query params.
    Returns:
        Validated integer depth.
    """
    try:
        depth_int: int = int(depth)
    except (ValueError, TypeError):
        raise ValidationError(detail={'depth': _('Depth must be a valid integer.')})

    if depth_int < 1 or depth_int > 5:
        raise ValidationError(detail={'depth': _('Depth must be between 1 and 5.')})

    return depth_int


def validate_include_employees(include_employees: Optional[str]) -> bool:
    """
    Validate include_employees query parameter.

    Args:
        include_employees: Depth value from query params.
    Returns:
        Validated include_employees.
    """
    if include_employees is None:
        return True

    value_lower = include_employees.lower()
    if value_lower == 'true':
        return True
    if value_lower == 'false':
        return False

    raise ValidationError(detail={'include_employees': _('Must be "true" or "false"')})


def validate_delete_mode(mode: Optional[str]) -> None:
    """
    Validate delete mode query parameter.

    Args:
        mode: Delete mode query parameter value.
    """
    if mode is None:
        raise ValidationError({'mode': _('This query parameter is required.')})

    if mode not in ('cascade', 'reassign'):
        raise ValidationError({'mode': _('Mode must be "cascade" or "reassign".')})


def validate_reassign_to_department_id(reassign_to_department_id: Optional[str]) -> int:
    """
    Validate reassign_to_department_id query parameter.

    Args:
        reassign_to_department_id:
            Department ID from query params.

    Returns:
        Validated department ID as integer.
    """
    if not reassign_to_department_id:
        raise ValidationError({'reassign_to_department_id': _('This query parameter is required for reassign mode.')})
    try:
        reassign_to_department_id: int = int(reassign_to_department_id)
    except (TypeError, ValueError):
        raise ValidationError({
            'reassign_to_department_id': _('Must be a valid integer.')
        })
    return reassign_to_department_id
