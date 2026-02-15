"""Populate the database with demo data matching the README examples."""

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from api.models import (
    AuditEvent,
    CanonicalCustomer,
    EntityRecord,
    MappingLink,
    MatchSuggestion,
    SourceSystem,
)


class Command(BaseCommand):
    help = "Seed the database with demo source systems, records, customers, mappings, suggestions, and audit events."

    def handle(self, *args, **options):
        self.stdout.write("Seeding demo data …")

        # ── Users ─────────────────────────────────────────────
        admin_user, _ = User.objects.get_or_create(
            username="admin",
            defaults={"email": "admin@entitybridge.io", "is_staff": True, "is_superuser": True},
        )
        admin_user.set_password("admin")
        admin_user.save()

        steward, _ = User.objects.get_or_create(
            username="steward",
            defaults={"email": "steward@entitybridge.io", "is_staff": True},
        )
        steward.set_password("steward")
        steward.save()

        auditor, _ = User.objects.get_or_create(
            username="auditor",
            defaults={"email": "auditor@entitybridge.io"},
        )
        auditor.set_password("auditor")
        auditor.save()

        analyst, _ = User.objects.get_or_create(
            username="analyst",
            defaults={"email": "analyst@entitybridge.io"},
        )
        analyst.set_password("analyst")
        analyst.save()

        self.stdout.write("  Created users: admin, steward, auditor, analyst")

        # ── Source Systems ────────────────────────────────────
        crm, _ = SourceSystem.objects.get_or_create(
            key="crm", defaults={"name": "CRM System", "description": "Customer Relationship Management platform"},
        )
        erp, _ = SourceSystem.objects.get_or_create(
            key="erp", defaults={"name": "ERP System", "description": "Enterprise Resource Planning platform"},
        )
        logistics, _ = SourceSystem.objects.get_or_create(
            key="logistics", defaults={"name": "Logistics Platform", "description": "Shipping and logistics tracking"},
        )
        self.stdout.write("  Created source systems: CRM, ERP, Logistics")

        # ── Entity Records ────────────────────────────────────
        r1, _ = EntityRecord.objects.get_or_create(
            source_system=crm,
            external_id="CRM-1001",
            defaults={
                "name_raw": "ACME LTD",
                "email_raw": "info@acme.com",
                "phone_raw": "+302101111111",
                "country_raw": "GR",
            },
        )
        r2, _ = EntityRecord.objects.get_or_create(
            source_system=erp,
            external_id="ERP-7788",
            defaults={
                "name_raw": "ACME CORPORATION",
                "email_raw": "billing@acme.com",
                "phone_raw": "+302101111111",
                "country_raw": "GR",
            },
        )
        r3, _ = EntityRecord.objects.get_or_create(
            source_system=logistics,
            external_id="LOG-55",
            defaults={
                "name_raw": "ACME LTD (Inactive)",
                "country_raw": "GR",
            },
        )
        r4, _ = EntityRecord.objects.get_or_create(
            source_system=crm,
            external_id="CRM-2002",
            defaults={
                "name_raw": "Globex S.A.",
                "email_raw": "contact@globex.com",
                "phone_raw": "+33123456789",
                "country_raw": "FR",
            },
        )
        r5, _ = EntityRecord.objects.get_or_create(
            source_system=erp,
            external_id="ERP-9901",
            defaults={
                "name_raw": "GLOBEX SA",
                "email_raw": "accounts@globex.com",
                "phone_raw": "+33123456789",
                "country_raw": "FR",
            },
        )

        # Extra records for richer demo
        r6, _ = EntityRecord.objects.get_or_create(
            source_system=crm,
            external_id="CRM-3003",
            defaults={
                "name_raw": "Initech LLC",
                "email_raw": "hello@initech.com",
                "phone_raw": "+14155551234",
                "country_raw": "US",
            },
        )
        r7, _ = EntityRecord.objects.get_or_create(
            source_system=erp,
            external_id="ERP-4040",
            defaults={
                "name_raw": "INITECH",
                "email_raw": "accounts@initech.com",
                "phone_raw": "+14155551234",
                "country_raw": "US",
            },
        )
        self.stdout.write("  Created 7 entity records")

        # ── Canonical Customers ───────────────────────────────
        c1, _ = CanonicalCustomer.objects.get_or_create(display_name="ACME Ltd")
        c2, _ = CanonicalCustomer.objects.get_or_create(display_name="Globex S.A.")
        c3, _ = CanonicalCustomer.objects.get_or_create(display_name="Initech LLC")
        self.stdout.write("  Created 3 canonical customers")

        # ── Mapping Links ─────────────────────────────────────
        MappingLink.objects.get_or_create(
            canonical_customer=c1, entity_record=r1,
            defaults={"status": "approved", "link_type": "identity", "created_by": steward},
        )
        MappingLink.objects.get_or_create(
            canonical_customer=c1, entity_record=r2,
            defaults={"status": "approved", "link_type": "identity", "created_by": steward},
        )
        MappingLink.objects.get_or_create(
            canonical_customer=c1, entity_record=r3,
            defaults={"status": "approved", "link_type": "alias", "created_by": steward},
        )
        MappingLink.objects.get_or_create(
            canonical_customer=c2, entity_record=r4,
            defaults={"status": "approved", "link_type": "identity", "created_by": steward},
        )
        MappingLink.objects.get_or_create(
            canonical_customer=c2, entity_record=r5,
            defaults={"status": "approved", "link_type": "identity", "created_by": steward},
        )
        self.stdout.write("  Created 5 approved mapping links")

        # ── Match Suggestions ─────────────────────────────────
        MatchSuggestion.objects.get_or_create(
            entity_record=r2, candidate_canonical=c1,
            defaults={
                "score": 94.2,
                "reasons": {"name_similarity": 0.92, "phone_match": True, "country_match": True},
                "status": "accepted",
                "reviewed_by": steward,
            },
        )
        MatchSuggestion.objects.get_or_create(
            entity_record=r3, candidate_canonical=c1,
            defaults={
                "score": 81.6,
                "reasons": {"name_similarity": 0.88, "country_match": True},
                "status": "accepted",
                "reviewed_by": steward,
            },
        )
        MatchSuggestion.objects.get_or_create(
            entity_record=r5, candidate_canonical=c2,
            defaults={
                "score": 96.1,
                "reasons": {"name_similarity": 0.95, "phone_match": True},
                "status": "accepted",
                "reviewed_by": steward,
            },
        )
        MatchSuggestion.objects.get_or_create(
            entity_record=r1, candidate_canonical=c2,
            defaults={
                "score": 22.4,
                "reasons": {"name_similarity": 0.31},
                "status": "rejected",
                "reviewed_by": steward,
            },
        )
        # Pending suggestions for demo inbox
        MatchSuggestion.objects.get_or_create(
            entity_record=r7, candidate_canonical=c3,
            defaults={
                "score": 91.5,
                "reasons": {"name_similarity": 0.93, "phone_match": True, "country_match": True},
                "status": "pending",
            },
        )
        MatchSuggestion.objects.get_or_create(
            entity_record=r6, candidate_canonical=c3,
            defaults={
                "score": 88.0,
                "reasons": {"name_similarity": 0.90, "phone_match": True, "country_match": True},
                "status": "pending",
            },
        )
        self.stdout.write("  Created 6 match suggestions (4 resolved, 2 pending)")

        # ── Audit Events ──────────────────────────────────────
        AuditEvent.objects.get_or_create(
            action="record.ingested", entity_type="entity_record", entity_id=str(r1.id),
            defaults={"actor": steward, "after": {"external_id": "CRM-1001"}},
        )
        AuditEvent.objects.get_or_create(
            action="suggestion.accepted", entity_type="match_suggestion", entity_id=str(r2.id),
            defaults={"actor": steward, "before": {"status": "pending"}, "after": {"status": "accepted"}},
        )
        AuditEvent.objects.get_or_create(
            action="mapping.created", entity_type="mapping_link", entity_id=str(r2.id),
            defaults={
                "actor": steward,
                "after": {"canonical_id": str(c1.id), "record_id": str(r2.id)},
            },
        )
        self.stdout.write("  Created audit events")

        self.stdout.write(self.style.SUCCESS("\nDemo data seeded successfully!"))
        self.stdout.write("  Login credentials:")
        self.stdout.write("    admin   / admin    (superuser)")
        self.stdout.write("    steward / steward  (staff)")
        self.stdout.write("    auditor / auditor")
        self.stdout.write("    analyst / analyst")
