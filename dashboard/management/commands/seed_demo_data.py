import os

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from dashboard.models import (
    BugDetail,
    LogicTrack,
    Milestone,
    Project,
    ReproductionStep,
    Task,
)


class Command(BaseCommand):
    help = "Create test-only student/admin accounts and sample sprint data."

    def handle(self, *args, **options):
        values = {
            "student_username": os.environ.get("TASKCRAFT_DEMO_STUDENT_USERNAME", "").strip(),
            "student_password": os.environ.get("TASKCRAFT_DEMO_STUDENT_PASSWORD", ""),
            "admin_username": os.environ.get("TASKCRAFT_DEMO_ADMIN_USERNAME", "").strip(),
            "admin_password": os.environ.get("TASKCRAFT_DEMO_ADMIN_PASSWORD", ""),
        }
        missing = [key for key, value in values.items() if not value]
        if missing:
            raise CommandError(
                "Set all four TASKCRAFT_DEMO_STUDENT/ADMIN_USERNAME/PASSWORD "
                "environment variables before seeding demo data."
            )
        if values["student_username"] == values["admin_username"]:
            raise CommandError("Student and admin-role usernames must be different.")

        User = get_user_model()
        with transaction.atomic():
            student = self._get_or_create_user(
                User,
                values["student_username"],
                values["student_password"],
                User.Role.STUDENT,
            )
            self._get_or_create_user(
                User,
                values["admin_username"],
                values["admin_password"],
                User.Role.ADMIN,
            )
            self._seed_project(student)

        self.stdout.write(self.style.SUCCESS("Demo accounts and sample data are ready."))

    @staticmethod
    def _get_or_create_user(User, username, password, role):
        user, created = User.objects.get_or_create(
            username=username,
            defaults={"role": role, "email": ""},
        )
        if user.role != role:
            raise CommandError(
                f"Existing account {username!r} does not have the required {role} role."
            )
        if created or not user.check_password(password):
            user.set_password(password)
            user.save(update_fields=("password",))
        return user

    @staticmethod
    def _seed_project(student):
        project, _ = Project.objects.get_or_create(
            owner=student,
            name="TaskCraft Demo Game",
            defaults={
                "description": "Sample project to explore the sprint board and bug workflow.",
            },
        )
        milestone, _ = Milestone.objects.get_or_create(
            project=project,
            name="Playable prototype",
            defaults={"description": "Complete the first playable gameplay loop."},
        )
        tracks = {track.slug: track for track in LogicTrack.objects.all()}
        if set(tracks) != {"game-loop", "ui-ux", "state-logic", "active-bugs"}:
            raise CommandError("Expected built-in logic tracks are missing; apply migrations first.")

        task, _ = Task.objects.get_or_create(
            project=project,
            title="Implement player movement",
            defaults={
                "logic_track": tracks["game-loop"],
                "milestone": milestone,
                "description": "Add responsive movement controls to the player character.",
                "status": Task.Status.IN_PROGRESS,
            },
        )
        Task.objects.get_or_create(
            project=project,
            title="Add pause menu layout",
            defaults={
                "logic_track": tracks["ui-ux"],
                "milestone": milestone,
                "description": "Create a readable pause menu with resume and quit actions.",
            },
        )
        bug_task, _ = Task.objects.get_or_create(
            project=project,
            title="Character can leave the play area",
            defaults={
                "logic_track": tracks["active-bugs"],
                "description": "Movement near the right edge can move the character off-screen.",
            },
        )
        bug, _ = BugDetail.objects.get_or_create(
            task=bug_task,
            defaults={
                "priority": BugDetail.Priority.MEDIUM,
                "error_log": "Player position exceeds the visible play area boundary.",
            },
        )
        ReproductionStep.objects.get_or_create(
            bug_detail=bug,
            number=1,
            defaults={"instruction": "Start the demo level."},
        )
        ReproductionStep.objects.get_or_create(
            bug_detail=bug,
            number=2,
            defaults={"instruction": "Hold the right movement control until the edge."},
        )
