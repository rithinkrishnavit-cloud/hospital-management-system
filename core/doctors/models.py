from django.db import models
from django.conf import settings
from departments.models import Department


class Doctor(models.Model):

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    qualification = models.CharField(max_length=150)
    specialization = models.CharField(max_length=150)
    experience = models.PositiveIntegerField()

    def __str__(self):
        return self.user.username
