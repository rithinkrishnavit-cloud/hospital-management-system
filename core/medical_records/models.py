from django.db import models
from patients.models import Patient
from doctors.models import Doctor


# Oro field-inte purpose
# - patient – Ethu patient-inte record aanu.
# - doctor – Record create cheytha doctor.
# - symptoms – Patient-inte symptoms.
# - diagnosis – Doctor kandethiya diagnosis.
# - treatment – Treatment details.
# - medical_report – Medical report upload cheyyan.
# - created_at – Record create cheytha date and time.
class MedicalRecord(models.Model):

    patient = models.ForeignKey(
        Patient, on_delete=models.CASCADE, related_name="medical_records"
    )

    doctor = models.ForeignKey(
        Doctor, on_delete=models.CASCADE, related_name="medical_records"
    )

    symptoms = models.TextField()

    diagnosis = models.TextField()

    treatment = models.TextField()

    medical_report = models.FileField(
        upload_to="medical_reports/", blank=True, null=True
    )

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.patient.user.username} - {self.diagnosis[:30]}"
