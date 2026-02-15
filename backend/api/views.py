from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.db.models import Count, Q
from django.http import JsonResponse
from django.utils import timezone
from django.views.decorators.http import require_GET
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response

from .models import (
    AuditEvent,
    CanonicalCustomer,
    EntityRecord,
    MappingLink,
    MatchSuggestion,
    SourceSystem,
)
from .serializers import (
    AuditEventSerializer,
    CanonicalCustomerSerializer,
    CurrentUserSerializer,
    EntityRecordSerializer,
    LoginSerializer,
    MappingLinkSerializer,
    MatchSuggestionSerializer,
    SourceSystemSerializer,
)


# ── Helpers ───────────────────────────────────────────────────
def _create_audit(actor, action_name, entity_type, entity_id, before=None, after=None):
    AuditEvent.objects.create(
        actor=actor,
        action=action_name,
        entity_type=entity_type,
        entity_id=str(entity_id),
        before=before,
        after=after,
    )


# ── Health Check (public) ────────────────────────────────────
@require_GET
def healthcheck(_request):
    return JsonResponse({
        "status": "ok",
        "service": "EntityBridge API",
    })


# ── Auth Views ────────────────────────────────────────────────
@api_view(["POST"])
@permission_classes([permissions.AllowAny])
def login_view(request):
    serializer = LoginSerializer(data=request.data)
    serializer.is_valid(raise_exception=True)
    user = authenticate(
        request,
        username=serializer.validated_data["username"],
        password=serializer.validated_data["password"],
    )
    if user is None:
        return Response({"detail": "Invalid credentials."}, status=status.HTTP_401_UNAUTHORIZED)
    login(request, user)
    return Response(CurrentUserSerializer(user).data)


@api_view(["POST"])
@permission_classes([permissions.IsAuthenticated])
def logout_view(request):
    logout(request)
    return Response({"detail": "Logged out."})


@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def me_view(request):
    return Response(CurrentUserSerializer(request.user).data)


# ── Dashboard Stats ──────────────────────────────────────────
@api_view(["GET"])
@permission_classes([permissions.IsAuthenticated])
def dashboard_stats(request):
    return Response({
        "source_systems": SourceSystem.objects.filter(is_active=True).count(),
        "entity_records": EntityRecord.objects.count(),
        "canonical_customers": CanonicalCustomer.objects.count(),
        "approved_mappings": MappingLink.objects.filter(status=MappingLink.Status.APPROVED).count(),
        "pending_suggestions": MatchSuggestion.objects.filter(status=MatchSuggestion.Status.PENDING).count(),
        "total_audit_events": AuditEvent.objects.count(),
    })


# ── Source System ────────────────────────────────────────────
class SourceSystemViewSet(viewsets.ModelViewSet):
    serializer_class = SourceSystemSerializer
    filterset_fields = ["is_active"]
    search_fields = ["name", "key"]
    ordering_fields = ["name", "created_at"]

    def get_queryset(self):
        return SourceSystem.objects.annotate(record_count=Count("entity_records"))


# ── Entity Record ────────────────────────────────────────────
class EntityRecordViewSet(viewsets.ModelViewSet):
    serializer_class = EntityRecordSerializer
    filterset_fields = ["source_system", "country_norm"]
    search_fields = ["name_raw", "name_norm", "email_norm", "external_id"]
    ordering_fields = ["name_raw", "created_at"]

    def get_queryset(self):
        return EntityRecord.objects.select_related("source_system")

    def perform_create(self, serializer):
        instance = serializer.save()
        _create_audit(
            self.request.user,
            AuditEvent.Action.RECORD_INGESTED,
            "entity_record",
            instance.id,
            after={"external_id": instance.external_id, "name_raw": instance.name_raw},
        )

    def perform_update(self, serializer):
        old = self.get_object()
        old_data = EntityRecordSerializer(old).data
        instance = serializer.save()
        _create_audit(
            self.request.user,
            AuditEvent.Action.RECORD_UPDATED,
            "entity_record",
            instance.id,
            before=old_data,
            after=EntityRecordSerializer(instance).data,
        )


# ── Canonical Customer ──────────────────────────────────────
class CanonicalCustomerViewSet(viewsets.ModelViewSet):
    serializer_class = CanonicalCustomerSerializer
    search_fields = ["display_name", "display_name_norm"]
    ordering_fields = ["display_name", "created_at"]

    def get_queryset(self):
        return CanonicalCustomer.objects.annotate(
            record_count=Count(
                "mapping_links",
                filter=Q(mapping_links__status=MappingLink.Status.APPROVED),
            ),
        )

    @action(detail=True, methods=["get"])
    def records(self, request, pk=None):
        """Return all approved entity records linked to this canonical customer."""
        customer = self.get_object()
        links = customer.mapping_links.filter(status=MappingLink.Status.APPROVED).select_related(
            "entity_record__source_system",
        )
        records = [link.entity_record for link in links]
        serializer = EntityRecordSerializer(records, many=True)
        return Response(serializer.data)


# ── Mapping Link ─────────────────────────────────────────────
class MappingLinkViewSet(viewsets.ModelViewSet):
    serializer_class = MappingLinkSerializer
    filterset_fields = ["status", "link_type", "canonical_customer", "entity_record"]
    ordering_fields = ["created_at", "status"]

    def get_queryset(self):
        return MappingLink.objects.select_related(
            "canonical_customer", "entity_record__source_system", "created_by",
        )

    def perform_create(self, serializer):
        instance = serializer.save(created_by=self.request.user)
        _create_audit(
            self.request.user,
            AuditEvent.Action.MAPPING_CREATED,
            "mapping_link",
            instance.id,
            after={
                "canonical_customer": str(instance.canonical_customer_id),
                "entity_record": str(instance.entity_record_id),
                "status": instance.status,
            },
        )

    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        mapping = self.get_object()
        old_status = mapping.status
        mapping.status = MappingLink.Status.APPROVED
        mapping.save()
        _create_audit(
            request.user,
            AuditEvent.Action.MAPPING_APPROVED,
            "mapping_link",
            mapping.id,
            before={"status": old_status},
            after={"status": mapping.status},
        )
        return Response(MappingLinkSerializer(mapping).data)

    @action(detail=True, methods=["post"])
    def revoke(self, request, pk=None):
        mapping = self.get_object()
        old_status = mapping.status
        mapping.status = MappingLink.Status.REVOKED
        mapping.save()
        _create_audit(
            request.user,
            AuditEvent.Action.MAPPING_REVOKED,
            "mapping_link",
            mapping.id,
            before={"status": old_status},
            after={"status": mapping.status},
        )
        return Response(MappingLinkSerializer(mapping).data)


# ── Match Suggestion ─────────────────────────────────────────
class MatchSuggestionViewSet(viewsets.ModelViewSet):
    serializer_class = MatchSuggestionSerializer
    filterset_fields = ["status", "entity_record", "candidate_canonical"]
    ordering_fields = ["score", "created_at"]

    def get_queryset(self):
        return MatchSuggestion.objects.select_related(
            "entity_record__source_system", "candidate_canonical", "reviewed_by",
        )

    @action(detail=True, methods=["post"])
    def accept(self, request, pk=None):
        suggestion = self.get_object()
        if suggestion.status != MatchSuggestion.Status.PENDING:
            return Response(
                {"detail": f"Cannot accept a suggestion with status '{suggestion.status}'."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        old_status = suggestion.status
        suggestion.status = MatchSuggestion.Status.ACCEPTED
        suggestion.reviewed_by = request.user
        suggestion.reviewed_at = timezone.now()
        suggestion.save()

        _create_audit(
            request.user,
            AuditEvent.Action.SUGGESTION_ACCEPTED,
            "match_suggestion",
            suggestion.id,
            before={"status": old_status},
            after={"status": suggestion.status},
        )

        # Auto-create an approved mapping link
        mapping, created = MappingLink.objects.get_or_create(
            canonical_customer=suggestion.candidate_canonical,
            entity_record=suggestion.entity_record,
            defaults={
                "status": MappingLink.Status.APPROVED,
                "link_type": MappingLink.LinkType.IDENTITY,
                "created_by": request.user,
            },
        )
        if created:
            _create_audit(
                request.user,
                AuditEvent.Action.MAPPING_CREATED,
                "mapping_link",
                mapping.id,
                after={
                    "canonical_customer": str(mapping.canonical_customer_id),
                    "entity_record": str(mapping.entity_record_id),
                    "status": mapping.status,
                    "auto_created_from_suggestion": str(suggestion.id),
                },
            )

        return Response(MatchSuggestionSerializer(suggestion).data)

    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        suggestion = self.get_object()
        if suggestion.status != MatchSuggestion.Status.PENDING:
            return Response(
                {"detail": f"Cannot reject a suggestion with status '{suggestion.status}'."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        old_status = suggestion.status
        suggestion.status = MatchSuggestion.Status.REJECTED
        suggestion.reviewed_by = request.user
        suggestion.reviewed_at = timezone.now()
        suggestion.save()

        _create_audit(
            request.user,
            AuditEvent.Action.SUGGESTION_REJECTED,
            "match_suggestion",
            suggestion.id,
            before={"status": old_status},
            after={"status": suggestion.status},
        )
        return Response(MatchSuggestionSerializer(suggestion).data)


# ── Audit Event (read-only) ─────────────────────────────────
class AuditEventViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = AuditEventSerializer
    filterset_fields = ["action", "entity_type", "actor"]
    search_fields = ["entity_id", "action"]
    ordering_fields = ["created_at"]

    def get_queryset(self):
        return AuditEvent.objects.select_related("actor")
