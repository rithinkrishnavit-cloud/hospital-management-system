from django.db import models
from patients.models import Patient
from doctors.models import Doctor


# 1. Prescription
# - Patient
# - Doctor
# - Created Date
# Oru prescription ethu patient-inum ethu doctor-inum aanennu store cheyyum.

# 2. PrescriptionItem
# - Medicine Name
# - Dosage
# - Frequency
# - Duration

class Prescription(models.Model):

    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name="prescriptions"
    )

    doctor = models.ForeignKey(
        Doctor, on_delete=models.CASCADE, related_name="prescriptions"
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient.user.username} - {self.created_at.date()}"


class PrescriptionItem(models.Model):

    prescription = models.ForeignKey(
        Prescription, on_delete=models.CASCADE, related_name="items"
    )

    medicine_name = models.CharField(max_length=150)

    dosage = models.CharField(max_length=100)

    frequency = models.CharField(max_length=100)

    duration = models.CharField(max_length=100)

    def __str__(self):
        return self.medicine_name
