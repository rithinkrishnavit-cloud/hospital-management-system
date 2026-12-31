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
            ("admin_users", reverse("admin_users")),
            ("admin_doctors", reverse("admin_doctors")),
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
            self.assertContains(response, "Manage Users")
            self.assertContains(response, "Manage Doctors")
            self.assertContains(response, "Manage Departments")
            self.assertContains(response, reverse("admin_dashboard"))
            self.assertContains(response, reverse("admin_users"))
            self.assertContains(response, reverse("admin_doctors"))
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


class AdminUserManagementTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(
            username="admin@everwell.com",
            email="admin@everwell.com",
            password="Password123!",
            first_name="Main",
            last_name="Admin",
            role=User.Role.ADMIN,
        )
        self.doctor_user = User.objects.create_user(
            username="doc@everwell.com",
            email="doc@everwell.com",
            password="Password123!",
            first_name="Alice",
            last_name="Smith",
            role=User.Role.DOCTOR,
        )
        self.patient_user = User.objects.create_user(
            username="patient@everwell.com",
            email="patient@everwell.com",
            password="Password123!",
            first_name="John",
            last_name="Doe",
            role=User.Role.PATIENT,
        )

    def test_non_admin_cannot_access_manage_users(self):
        self.client.force_login(self.patient_user)
        self.assertEqual(self.client.get(reverse("admin_users")).status_code, 403)
        self.assertEqual(
            self.client.get(
                reverse("admin_user_detail", args=[self.doctor_user.id])
            ).status_code,
            403,
        )
        self.assertEqual(
            self.client.post(
                reverse("admin_toggle_user_status", args=[self.doctor_user.id])
            ).status_code,
            403,
        )

    def test_search_and_role_filter(self):
        self.client.force_login(self.admin_user)

        resp_search = self.client.get(reverse("admin_users"), {"search": "Alice"})
        self.assertEqual(resp_search.status_code, 200)
        self.assertContains(resp_search, "doc@everwell.com")
        self.assertNotContains(resp_search, "patient@everwell.com")

        resp_role = self.client.get(reverse("admin_users"), {"role": "PATIENT"})
        self.assertEqual(resp_role.status_code, 200)
        self.assertContains(resp_role, "patient@everwell.com")
        self.assertNotContains(resp_role, "doc@everwell.com")

    def test_view_and_edit_user_prevent_duplicate_email(self):
        self.client.force_login(self.admin_user)

        detail_resp = self.client.get(
            reverse("admin_user_detail", args=[self.patient_user.id])
        )
        self.assertEqual(detail_resp.status_code, 200)
        self.assertContains(detail_resp, "patient@everwell.com")
        self.assertNotContains(detail_resp, "pbkdf2_")

        # Duplicate email rejected
        dup_resp = self.client.post(
            reverse("admin_edit_user", args=[self.patient_user.id]),
            {
                "first_name": "John",
                "last_name": "Doe",
                "email": "doc@everwell.com",
                "role": "PATIENT",
                "is_active": "on",
            },
        )
        self.assertEqual(dup_resp.status_code, 200)
        self.assertContains(dup_resp, "already in use")

        # Valid update succeeds
        ok_resp = self.client.post(
            reverse("admin_edit_user", args=[self.patient_user.id]),
            {
                "first_name": "Johnny",
                "last_name": "Updated",
                "email": "johnny@everwell.com",
                "role": "PATIENT",
                "is_active": "on",
            },
            follow=True,
        )
        self.assertEqual(ok_resp.status_code, 200)
        self.patient_user.refresh_from_db()
        self.assertEqual(self.patient_user.first_name, "Johnny")
        self.assertEqual(self.patient_user.email, "johnny@everwell.com")

    def test_toggle_status_and_prevent_self_deactivation(self):
        self.client.force_login(self.admin_user)

        # Cannot deactivate own account
        self_resp = self.client.post(
            reverse("admin_toggle_user_status", args=[self.admin_user.id]),
            follow=True,
        )
        self.assertEqual(self_resp.status_code, 200)
        self.admin_user.refresh_from_db()
        self.assertTrue(self.admin_user.is_active)
        self.assertContains(self_resp, "cannot deactivate your own")

        # Deactivate & reactivate another user
        self.client.post(
            reverse("admin_toggle_user_status", args=[self.doctor_user.id])
        )
        self.doctor_user.refresh_from_db()
        self.assertFalse(self.doctor_user.is_active)

        self.client.post(
            reverse("admin_toggle_user_status", args=[self.doctor_user.id])
        )
        self.doctor_user.refresh_from_db()
        self.assertTrue(self.doctor_user.is_active)
