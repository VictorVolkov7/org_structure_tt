import pytest

from rest_framework.test import APIClient

from apps.structure.models import Department


@pytest.fixture
def client_user():
    return APIClient()


@pytest.fixture
def departments():
    department_1 = Department.objects.create(name='Отдел 1')
    department_1_1 = Department.objects.create(name='Отдел 1.1', parent=department_1)
    department_1_2 = Department.objects.create(name='Отдел 1.2', parent=department_1)
    department_1_1_1 = Department.objects.create(name='Отдел 1.1.1', parent=department_1_1)
    return {
        'department_1': department_1,
        'department_1_1': department_1_1,
        'department_1_2': department_1_2,
        'department_1_1_1': department_1_1_1,
    }
