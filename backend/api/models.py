import uuid

from django.conf import settings
from django.db import models


class SourceSystem(models.Model):
    """External platform (e.g., CRM, ERP, Logistics) that owns customer records."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    key = models.CharField(max_length=50, unique=True, help_text="Short identifier, e.g. 'crm', 'erp'")
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


class CanonicalCustomer(models.Model):
    """Unified representation of a real-world customer."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    display_name = models.CharField(max_length=300)
    display_name_norm = models.CharField(
        max_length=300,
        blank=True,
        default="",
        db_index=True,
        help_text="Lowercased, stripped version of display_name for matching.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["display_name"]
        verbose_name_plural = "canonical customers"

    def save(self, *args, **kwargs):
        if self.display_name:
            self.display_name_norm = self.display_name.strip().lower()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.display_name


class EntityRecord(models.Model):
    """Customer record as it exists in a specific source system."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    source_system = models.ForeignKey(
        SourceSystem,
        on_delete=models.CASCADE,
        related_name="entity_records",
    )
    external_id = models.CharField(max_length=200, help_text="ID in the source system, e.g. CRM-1001")
    name_raw = models.CharField(max_length=300, help_text="Original name from source system")
    name_norm = models.CharField(max_length=300, blank=True, default="", db_index=True)
    email_raw = models.EmailField(blank=True, default="")
    email_norm = models.CharField(max_length=254, blank=True, default="", db_index=True)
    phone_raw = models.CharField(max_length=50, blank=True, default="")
    phone_norm = models.CharField(max_length=50, blank=True, default="")
    country_raw = models.CharField(max_length=100, blank=True, default="")
    country_norm = models.CharField(max_length=10, blank=True, default="", db_index=True)
    metadata = models.JSONField(default=dict, blank=True, help_text="Additional attributes from source")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = [("source_system", "external_id")]

    def save(self, *args, **kwargs):
        if self.name_raw:
            self.name_norm = self.name_raw.strip().lower()
        if self.email_raw:
            self.email_norm = self.email_raw.strip().lower()
        if self.phone_raw:
            self.phone_norm = self.phone_raw.strip().replace(" ", "").replace("-", "")
        if self.country_raw:
            self.country_norm = self.country_raw.strip().upper()[:10]
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.source_system.key}:{self.external_id} – {self.name_raw}"


class MappingLink(models.Model):
    """Approved relationship between an entity record and a canonical customer."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        APPROVED = "approved", "Approved"
        REJECTED = "rejected", "Rejected"
        REVOKED = "revoked", "Revoked"

    class LinkType(models.TextChoices):
        IDENTITY = "identity", "Identity"
        ALIAS = "alias", "Alias"
        SUBSIDIARY = "subsidiary", "Subsidiary"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    canonical_customer = models.ForeignKey(
        CanonicalCustomer,
        on_delete=models.CASCADE,
        related_name="mapping_links",
    )
    entity_record = models.ForeignKey(
        EntityRecord,
        on_delete=models.CASCADE,
        related_name="mapping_links",
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    link_type = models.CharField(max_length=20, choices=LinkType.choices, default=LinkType.IDENTITY)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="created_mappings",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        unique_together = [("canonical_customer", "entity_record")]

    def __str__(self):
        return f"{self.entity_record} → {self.canonical_customer} ({self.status})"


class MatchSuggestion(models.Model):
    """System-generated recommendation that a record matches a canonical customer."""

    class Status(models.TextChoices):
        PENDING = "pending", "Pending"
        ACCEPTED = "accepted", "Accepted"
        REJECTED = "rejected", "Rejected"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    entity_record = models.ForeignKey(
        EntityRecord,
        on_delete=models.CASCADE,
        related_name="match_suggestions",
    )
    candidate_canonical = models.ForeignKey(
        CanonicalCustomer,
        on_delete=models.CASCADE,
        related_name="match_suggestions",
    )
    score = models.FloatField(help_text="Confidence score 0–100")
    reasons = models.JSONField(
        default=dict,
        blank=True,
        help_text="Breakdown of match rationale, e.g. name_similarity, phone_match.",
    )
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING, db_index=True)
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reviewed_suggestions",
    )
    reviewed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-score"]

    def __str__(self):
        return f"Match({self.entity_record} → {self.candidate_canonical}, score={self.score})"


class AuditEvent(models.Model):
    """Immutable audit trail entry."""

    class Action(models.TextChoices):
        RECORD_INGESTED = "record.ingested", "Record Ingested"
        RECORD_UPDATED = "record.updated", "Record Updated"
        SUGGESTION_CREATED = "suggestion.created", "Suggestion Created"
        SUGGESTION_ACCEPTED = "suggestion.accepted", "Suggestion Accepted"
        SUGGESTION_REJECTED = "suggestion.rejected", "Suggestion Rejected"
        MAPPING_CREATED = "mapping.created", "Mapping Created"
        MAPPING_APPROVED = "mapping.approved", "Mapping Approved"
        MAPPING_REVOKED = "mapping.revoked", "Mapping Revoked"
        AUDIT_VIEWED = "audit.viewed", "Audit Viewed"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_events",
    )
    action = models.CharField(max_length=50, choices=Action.choices, db_index=True)
    entity_type = models.CharField(
        max_length=50,
        help_text="Model name, e.g. entity_record, mapping_link",
    )
    entity_id = models.CharField(max_length=100, help_text="Primary key of the affected object")
    before = models.JSONField(null=True, blank=True, help_text="Snapshot before the change")
    after = models.JSONField(null=True, blank=True, help_text="Snapshot after the change")
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.created_at}] {self.action} on {self.entity_type}:{self.entity_id}"
