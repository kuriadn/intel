from rest_framework import status
from rest_framework.exceptions import PermissionDenied
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.applications.models import Application
from apps.intelligence.models import IntelligenceExecution
from apps.intelligence.serializers import (
    IntelligenceExecuteRequestSerializer,
    IntelligenceExecuteResponseSerializer,
    IntelligenceExecutionDetailSerializer,
)
from apps.organisations.models import Organisation
from apps.workspaces.models import Workspace
from core.execution.service import IntelligenceExecutionError, execute_intelligence_sync
from core.permissions.checks import (
    ROLE_ANALYST,
    ROLE_DEVELOPER,
    ROLE_ORG_ADMIN,
    ROLE_PLATFORM_ADMIN,
    ROLE_WORKSPACE_ADMIN,
    require_role,
)
from core.tenancy.context import get_tenant_context


class IntelligenceExecuteView(APIView):
    def post(self, request: Request) -> Response:
        ctx = get_tenant_context()
        if ctx is None:
            return Response(
                {"detail": "Tenant context required."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        if not require_role(
            ctx.identity,
            ROLE_DEVELOPER,
            ROLE_ANALYST,
            ROLE_ORG_ADMIN,
            ROLE_WORKSPACE_ADMIN,
            ROLE_PLATFORM_ADMIN,
        ):
            raise PermissionDenied("Insufficient role for intelligence execution.")

        payload = IntelligenceExecuteRequestSerializer(data=request.data)
        payload.is_valid(raise_exception=True)
        data = payload.validated_data

        if data.get("execution_mode") != "sync":
            return Response(
                {"detail": "Only sync execution_mode is supported in this version."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        organisation = Organisation.objects.get(pk=ctx.organisation_pk)
        workspace = Workspace.objects.get(pk=ctx.workspace_pk)
        application = Application.objects.get(pk=ctx.application_pk) if ctx.application_pk else None
        if application is None:
            return Response(
                {"detail": "Application context required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        model_slug = (data.get("model_slug") or "").strip() or None
        try:
            execution = execute_intelligence_sync(
                identity=ctx.identity,
                application=application,
                organisation=organisation,
                workspace=workspace,
                task_description=data["task_description"],
                input_data=data.get("input_data") or {},
                model_slug=model_slug,
                max_output_tokens=data.get("max_output_tokens"),
            )
        except IntelligenceExecutionError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        response_body = {
            "execution_id": execution.public_id,
            "status": execution.status,
            "result": execution.result_payload or {},
            "usage": {
                "prompt_tokens": execution.prompt_tokens,
                "completion_tokens": execution.completion_tokens,
                "total_tokens": execution.total_tokens,
                "latency_ms": execution.latency_ms,
            },
            "warnings": [],
            "error": execution.error_message,
        }
        out = IntelligenceExecuteResponseSerializer(data=response_body)
        out.is_valid(raise_exception=True)
        if execution.status == IntelligenceExecution.Status.COMPLETED:
            code = status.HTTP_200_OK
        else:
            code = status.HTTP_502_BAD_GATEWAY
        return Response(out.data, status=code)


class IntelligenceExecutionDetailView(APIView):
    def get(self, request: Request, execution_id: str) -> Response:
        ctx = get_tenant_context()
        if ctx is None:
            return Response(
                {"detail": "Tenant context required."},
                status=status.HTTP_401_UNAUTHORIZED,
            )

        execution = IntelligenceExecution.objects.filter(
            public_id=execution_id,
            organisation_id=ctx.organisation_pk,
            workspace_id=ctx.workspace_pk,
        ).first()
        if execution is None:
            return Response({"detail": "Not found."}, status=status.HTTP_404_NOT_FOUND)

        return Response(IntelligenceExecutionDetailSerializer(execution).data)