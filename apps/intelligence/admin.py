from django.contrib import admin

from apps.intelligence.models import IntelligenceExecution, UsageRecord


class UsageRecordInline(admin.TabularInline):
    model = UsageRecord
    extra = 0
    readonly_fields = ("recorded_at",)


@admin.register(IntelligenceExecution)
class IntelligenceExecutionAdmin(admin.ModelAdmin):
    list_display = ("public_id", "status", "application", "organisation", "created_at")
    list_filter = ("status", "organisation")
    search_fields = ("public_id", "task_description")
    readonly_fields = ("public_id", "created_at", "completed_at")
    inlines = [UsageRecordInline]