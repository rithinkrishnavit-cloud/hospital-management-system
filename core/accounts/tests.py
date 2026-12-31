from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AdminSidebarNavigationTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(
            username="admin@everwell.com",
            email="admin@everwell.com",
            password="Password123!",
            first_name="Admin",
            last_name="User",
            role=User.Role.ADMIN,
        )

    def test_admin_pages_render_consistent_vertical_sidebar(self):
        self.client.force_login(self.admin_user)

        pages = [
            ("admin_dashboard", None),
            ("admin_departments", reverse("admin_departments")),
            ("admin_medical_records", reverse("admin_medical_records")),
            ("admin_prescriptions", reverse("admin_prescriptions")),
            ("admin_appointments", reverse("admin_appointments")),
        ]

        for url_name, active_href in pages:
            response = self.client.get(reverse(url_name))
            self.assertEqual(response.status_code, 200)
            self.assertContains(response, "Everwell Admin")
            self.assertContains(response, "Dashboard")
            self.assertContains(response, "Manage Departments")
            self.assertContains(response, reverse("admin_dashboard"))
            self.assertContains(response, reverse("admin_departments"))
            self.assertContains(response, "Manage All Medical Records")
            self.assertContains(response, "Manage All Prescriptions")
            self.assertContains(response, "Manage Appointments")
            self.assertContains(response, "Logout")
            self.assertContains(response, reverse("admin_medical_records"))
            self.assertContains(response, reverse("admin_prescriptions"))
            self.assertContains(response, reverse("admin_appointments"))
            self.assertContains(response, reverse("logout"))
            self.assertContains(response, 'aria-current="page"')
