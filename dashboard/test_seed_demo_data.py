import os
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase

from .models import BugDetail, Project, ReproductionStep, Task


class SeedDemoDataTests(TestCase):
    demo_environment = {
        "TASKCRAFT_DEMO_STUDENT_USERNAME": "demo-student",
        "TASKCRAFT_DEMO_STUDENT_PASSWORD": "Student-only-test-password-938!",
        "TASKCRAFT_DEMO_ADMIN_USERNAME": "demo-admin",
        "TASKCRAFT_DEMO_ADMIN_PASSWORD": "Admin-only-test-password-938!",
    }

    @patch.dict(os.environ, demo_environment)
    def test_seed_creates_role_accounts_and_sample_bug_workflow_idempotently(self):
        call_command("seed_demo_data")
        call_command("seed_demo_data")

        User = get_user_model()
        student = User.objects.get(username="demo-student")
        admin = User.objects.get(username="demo-admin")
        self.assertEqual(student.role, User.Role.STUDENT)
        self.assertEqual(admin.role, User.Role.ADMIN)
        self.assertTrue(
            student.check_password(
                self.demo_environment["TASKCRAFT_DEMO_STUDENT_PASSWORD"]
            )
        )
        self.assertTrue(
            admin.check_password(
                self.demo_environment["TASKCRAFT_DEMO_ADMIN_PASSWORD"]
            )
        )
        self.assertEqual(Project.objects.filter(owner=student).count(), 1)

        bug_task = Task.objects.get(
            project__owner=student,
            logic_track__slug="active-bugs",
        )
        bug = BugDetail.objects.get(task=bug_task)
        self.assertEqual(
            list(bug.reproduction_steps.values_list("number", flat=True)),
            [1, 2],
        )
        self.assertEqual(ReproductionStep.objects.filter(bug_detail=bug).count(), 2)

    def test_seed_requires_demo_credentials(self):
        with patch.dict(os.environ, {}, clear=False):
            for name in self.demo_environment:
                os.environ.pop(name, None)

            with self.assertRaisesMessage(CommandError, "Set all four"):
                call_command("seed_demo_data")

    @patch.dict(os.environ, demo_environment)
    def test_seed_updates_existing_demo_passwords_from_environment(self):
        call_command("seed_demo_data")
        student_password = "new-student-test-password-938!"
        admin_password = "new-admin-test-password-938!"
        os.environ["TASKCRAFT_DEMO_STUDENT_PASSWORD"] = student_password
        os.environ["TASKCRAFT_DEMO_ADMIN_PASSWORD"] = admin_password

        call_command("seed_demo_data")

        User = get_user_model()
        student = User.objects.get(username="demo-student")
        admin = User.objects.get(username="demo-admin")
        self.assertTrue(student.check_password(student_password))
        self.assertTrue(admin.check_password(admin_password))
        self.assertFalse(
            student.check_password(
                self.demo_environment["TASKCRAFT_DEMO_STUDENT_PASSWORD"]
            )
        )
        self.assertFalse(
            admin.check_password(
                self.demo_environment["TASKCRAFT_DEMO_ADMIN_PASSWORD"]
            )
        )
