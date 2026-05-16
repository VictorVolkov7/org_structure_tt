from http import HTTPStatus

import pytest
from django.urls import reverse


@pytest.mark.parametrize('data, result', [
    ({'name': 'Отдел 2', 'parent_id': 1}, {'name': 'Отдел 2', 'parent_id': 1}),
    ({'name': 'Отдел 2'}, {'name': 'Отдел 2', 'parent_id': None}),
    ({'name': '  Отдел 2  '}, {'name': 'Отдел 2', 'parent_id': None}),
    ({'name': 'Отдел 2', 'parent_id': None}, {'name': 'Отдел 2', 'parent_id': None}),
])
@pytest.mark.django_db
def test_department_create_success(client_user, departments, data, result):
    response = client_user.post(reverse('structure:department-create'), data=data, format='json')

    result['id'] = response.json()['id']
    assert response.status_code == HTTPStatus.CREATED
    assert response.json() == result


@pytest.mark.parametrize('data, result', [
    ({'name': 'Отдел 1'}, {'non_field_errors': ['Department with name "Отдел 1" already exists at this level.']}),
    ({'name': 'Отдел 2', 'parent_id': 999}, {'parent_id': ['Parent department does not exist.']}),
    ({'name': 'Отдел 2', 'parent_id': 'Отдел 1'}, {'parent_id': ['Parent department id must be an integer.']}),
    ({'name': 'Отдел 2', 'parent_id': -2}, {'parent_id': ['Parent department does not exist.']}),
    ({'name': 'Отдел 2' * 100}, {'name': ['Department name cannot exceed 200 characters.']}),
    ({'name': None}, {'name': ['Department name cannot be null.']}),
    ({'name': ''}, {'name': ['Department name cannot be empty.']}),
    ({'name': '             '}, {'name': ['Department name cannot be empty.']}),
])
@pytest.mark.django_db
def test_department_create_failed(client_user, departments, data, result):
    response = client_user.post(reverse('structure:department-create'), data=data, format='json')

    assert response.status_code == HTTPStatus.BAD_REQUEST
    assert response.json() == result
