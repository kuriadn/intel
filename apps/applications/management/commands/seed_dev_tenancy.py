from django.core.management.base import BaseCommand

from apps.applications.models import APIKey, Application
from apps.organisations.models import Organisation
from apps.workspaces.models import Workspace


class Command(BaseCommand):
    help = "Create dev organisation, workspace, application, and API key."

    def handle(self, *args, **options):
        org, _ = Organisation.objects.get_or_create(
            slug="fayvad-dev",
            defaults={"name": "Fayvad Dev"},
        )
        workspace, _ = Workspace.objects.get_or_create(
            organisation=org,
            slug="default",
            defaults={"name": "Default Workspace"},
        )
        app, created = Application.objects.get_or_create(
            organisation=org,
            slug="dev-client",
            defaults={
                "name": "Dev Client",
                "default_workspace": workspace,
            },
        )
        if not created and app.default_workspace_id != workspace.id:
            app.default_workspace = workspace
            app.save(update_fields=["default_workspace"])

        if app.api_keys.filter(is_active=True).exists():
            self.stdout.write(self.style.WARNING("Active API key already exists; not rotating."))
            self.stdout.write(f"Organisation: {org.slug}  Workspace: {workspace.slug}")
            self.stdout.write(f"Application: {app.slug}")
            return

        _, raw_key = APIKey.create_key(application=app, name="dev", roles=["developer"])
        self.stdout.write(self.style.SUCCESS("Dev tenancy ready."))
        self.stdout.write(f"Organisation: {org.slug}")
        self.stdout.write(f"Workspace: {workspace.slug}")
        self.stdout.write(f"Application: {app.slug}")
        self.stdout.write(self.style.WARNING(f"API key (store securely, shown once): {raw_key}"))