from rest_framework import serializers

from apps.intelligence.models import IntelligenceExecution


class IntelligenceExecuteRequestSerializer(serializers.Serializer):
    task_description = serializers.CharField(max_length=32000)
    input_data = serializers.JSONField(required=False, default=dict)
    execution_mode = serializers.ChoiceField(
        choices=["sync"],
        default="sync",
    )
    model_slug = serializers.CharField(required=False, allow_blank=True, max_length=64)
    max_output_tokens = serializers.IntegerField(required=False, min_value=1, max_value=8192)


class IntelligenceExecuteResponseSerializer(serializers.Serializer):
    execution_id = serializers.UUIDField()
    status = serializers.CharField()
    result = serializers.JSONField()
    usage = serializers.JSONField(required=False)
    warnings = serializers.ListField(child=serializers.CharField(), required=False)
    error = serializers.CharField(required=False, allow_blank=True)


class IntelligenceExecutionDetailSerializer(serializers.ModelSerializer):
    execution_id = serializers.UUIDField(source="public_id")
    model_slug = serializers.SerializerMethodField()
    provider_slug = serializers.SerializerMethodField()

    class Meta:
        model = IntelligenceExecution
        fields = (
            "execution_id",
            "status",
            "task_description",
            "input_data",
            "result_text",
            "result_payload",
            "error_message",
            "model_slug",
            "provider_slug",
            "prompt_tokens",
            "completion_tokens",
            "total_tokens",
            "latency_ms",
            "created_at",
            "completed_at",
        )

    def get_model_slug(self, obj: IntelligenceExecution) -> str | None:
        return obj.model.slug if obj.model_id else None

    def get_provider_slug(self, obj: IntelligenceExecution) -> str | None:
        return obj.provider.slug if obj.provider_id else None