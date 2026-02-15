from django.contrib import admin

from .models import (
    AuditEvent,
    CanonicalCustomer,
    EntityRecord,
    MappingLink,
    MatchSuggestion,
    SourceSystem,
)


@admin.register(SourceSystem)
class SourceSystemAdmin(admin.ModelAdmin):
    list_display = ["key", "name", "is_active", "created_at"]
    list_filter = ["is_active"]
    search_fields = ["key", "name"]


@admin.register(EntityRecord)
class EntityRecordAdmin(admin.ModelAdmin):
    list_display = ["external_id", "source_system", "name_raw", "email_norm", "country_norm", "created_at"]
    list_filter = ["source_system", "country_norm"]
    search_fields = ["name_raw", "external_id", "email_norm"]


@admin.register(CanonicalCustomer)
class CanonicalCustomerAdmin(admin.ModelAdmin):
    list_display = ["display_name", "display_name_norm", "created_at"]
    search_fields = ["display_name"]


@admin.register(MappingLink)
class MappingLinkAdmin(admin.ModelAdmin):
    list_display = ["entity_record", "canonical_customer", "status", "link_type", "created_by", "created_at"]
    list_filter = ["status", "link_type"]


@admin.register(MatchSuggestion)
class MatchSuggestionAdmin(admin.ModelAdmin):
    list_display = ["entity_record", "candidate_canonical", "score", "status", "created_at"]
    list_filter = ["status"]


@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ["action", "entity_type", "entity_id", "actor", "created_at"]
    list_filter = ["action", "entity_type"]
    search_fields = ["entity_id"]
    readonly_fields = ["id", "actor", "action", "entity_type", "entity_id", "before", "after", "created_at"]
