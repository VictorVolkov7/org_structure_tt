from django.urls import path

from .views import DepartmentCreateView, EmployeeCreateView, DepartmentDetailView

app_name = 'departments'

urlpatterns = [
    path('departments/', DepartmentCreateView.as_view(), name='department-create'),
    path('departments/<int:id>/', DepartmentDetailView.as_view(), name='department-detail'),
    path('departments/<int:id>/employees/', EmployeeCreateView.as_view(), name='employee-create'),
]
