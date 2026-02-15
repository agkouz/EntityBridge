from django.contrib.auth.models import User
from rest_framework import serializers

from .models import (
    AuditEvent,
    CanonicalCustomer,
    EntityRecord,
    MappingLink,
    MatchSuggestion,
    SourceSystem,
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email"]


# ── Source System ──────────────────────────────────────────────
class SourceSystemSerializer(serializers.ModelSerializer):
    record_count = serializers.IntegerField(read_only=True, required=False)

    class Meta:
        model = SourceSystem
        fields = [
            "id", "key", "name", "description", "is_active",
            "created_at", "updated_at", "record_count",
        ]
        read_only_fields = ["id", "created_at", "updated_at"]


# ── Entity Record ─────────────────────────────────────────────
class EntityRecordSerializer(serializers.ModelSerializer):
    source_system_name = serializers.CharField(source="source_system.name", read_only=True)
    source_system_key = serializers.CharField(source="source_system.key", read_only=True)

    class Meta:
        model = EntityRecord
        fields = [
            "id", "source_system", "source_system_name", "source_system_key",
            "external_id", "name_raw", "name_norm", "email_raw", "email_norm",
            "phone_raw", "phone_norm", "country_raw", "country_norm",
            "metadata", "created_at", "updated_at",
        ]
        read_only_fields = ["id", "name_norm", "email_norm", "phone_norm", "country_norm", "created_at", "updated_at"]


class EntityRecordBriefSerializer(serializers.ModelSerializer):
    """Lightweight serializer used when nesting records inside other responses."""
    source_system_key = serializers.CharField(source="source_system.key", read_only=True)

    class Meta:
        model = EntityRecord
        fields = ["id", "source_system_key", "external_id", "name_raw", "email_norm", "country_norm"]


# ── Canonical Customer ────────────────────────────────────────
class CanonicalCustomerSerializer(serializers.ModelSerializer):
    record_count = serializers.IntegerField(read_only=True, required=False)

    class Meta:
        model = CanonicalCustomer
        fields = [
            "id", "display_name", "display_name_norm",
            "created_at", "updated_at", "record_count",
        ]
        read_only_fields = ["id", "display_name_norm", "created_at", "updated_at"]


class CanonicalCustomerBriefSerializer(serializers.ModelSerializer):
    class Meta:
        model = CanonicalCustomer
        fields = ["id", "display_name"]


# ── Mapping Link ──────────────────────────────────────────────
class MappingLinkSerializer(serializers.ModelSerializer):
    canonical_customer_name = serializers.CharField(
        source="canonical_customer.display_name", read_only=True,
    )
    entity_record_detail = EntityRecordBriefSerializer(source="entity_record", read_only=True)
    created_by_username = serializers.CharField(source="created_by.username", read_only=True, default=None)

    class Meta:
        model = MappingLink
        fields = [
            "id", "canonical_customer", "canonical_customer_name",
            "entity_record", "entity_record_detail",
            "status", "link_type",
            "created_by", "created_by_username",
            "created_at", "updated_at",
        ]
        read_only_fields = ["id", "created_by", "created_at", "updated_at"]


# ── Match Suggestion ──────────────────────────────────────────
class MatchSuggestionSerializer(serializers.ModelSerializer):
    entity_record_detail = EntityRecordBriefSerializer(source="entity_record", read_only=True)
    candidate_canonical_detail = CanonicalCustomerBriefSerializer(source="candidate_canonical", read_only=True)
    reviewed_by_username = serializers.CharField(source="reviewed_by.username", read_only=True, default=None)

    class Meta:
        model = MatchSuggestion
        fields = [
            "id", "entity_record", "entity_record_detail",
            "candidate_canonical", "candidate_canonical_detail",
            "score", "reasons", "status",
            "reviewed_by", "reviewed_by_username", "reviewed_at",
            "created_at",
        ]
        read_only_fields = ["id", "reviewed_by", "reviewed_at", "created_at"]


# ── Audit Event ───────────────────────────────────────────────
class AuditEventSerializer(serializers.ModelSerializer):
    actor_username = serializers.CharField(source="actor.username", read_only=True, default=None)

    class Meta:
        model = AuditEvent
        fields = [
            "id", "actor", "actor_username", "action",
            "entity_type", "entity_id",
            "before", "after", "created_at",
        ]
        read_only_fields = fields  # Audit events are immutable


# ── Auth ──────────────────────────────────────────────────────
class LoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField(write_only=True)


class CurrentUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "username", "email", "is_staff"]
