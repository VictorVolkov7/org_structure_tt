from django.db import models
from django.utils.translation import gettext_lazy as _
from mptt.models import MPTTModel, TreeForeignKey


class Department(MPTTModel):
    """Department model."""
    name = models.CharField(
        max_length=200,
        verbose_name=_('Name')
    )
    parent = TreeForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='children',
        verbose_name=_('Parent department')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Creation date')
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Update date')
    )

    class Meta:
        verbose_name = _('Department')
        verbose_name_plural = _('Departments')
        unique_together = [['parent', 'name']]

    def __str__(self) -> str:
        """
        Uses the model name field.

        Return:
            String representation of Department model.
        """
        return self.name


class Employee(models.Model):
    """Employee model."""
    department = models.ForeignKey(
        'Department',
        on_delete=models.CASCADE,
        related_name='employees',
        verbose_name=_('Department')
    )
    full_name = models.CharField(
        max_length=200,
        verbose_name=_('Full name')
    )
    position = models.CharField(
        max_length=200,
        verbose_name=_('Position')
    )
    hired_at = models.DateField(
        null=True,
        blank=True,
        verbose_name=_('Hire date')
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name=_('Creation date')
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name=_('Update date')
    )

    class Meta:
        verbose_name = _('Employee')
        verbose_name_plural = _('Employees')

    def __str__(self) -> str:
        """
        Uses the model full_name and position fields.

        Return:
            String representation of Employee model.
        """
        return f'{self.full_name} - {self.position}'
