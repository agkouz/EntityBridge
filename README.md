# EntityBridge – Unified Customer Mapping & Reconciliation Platform

EntityBridge is a data reconciliation and identity resolution platform that unifies customer identities across disconnected enterprise systems such as CRM, ERP, and Logistics platforms. By ingesting, normalizing, reconciling, and auditing customer data, it provides a single, trusted view of each customer.

## Core Value Proposition
Companies lose money because the same customer exists differently across systems. EntityBridge unifies, reconciles, and audits customer identity across platforms so organizations can:

- Eliminate duplicate and conflicting customer records
- Improve data accuracy across systems
- Increase operational efficiency
- Ensure traceability and compliance through auditability
- Make informed decisions using unified customer intelligence

## Problem Statement
Modern enterprises fragment customer data across multiple systems (CRM, ERP, Logistics), each with distinct identifiers, naming conventions, and partial or outdated information. The same customer appears as multiple entities, leading to unreliable reporting, time-consuming manual reconciliation, and unpropagated changes across systems.

## Solution Overview
EntityBridge acts as a central reconciliation layer without replacing existing platforms. It:

- Ingests customer records from each source system
- Normalizes and stores system-specific representations
- Matches and links records representing the same real-world customer
- Maintains an auditable history of how and why records were linked
- Provides visibility into data quality and reconciliation health

## Key Concepts & Terminology
- **Source System**: External platform (e.g., CRM, ERP, Logistics) that owns customer records.
- **Entity Record**: Customer record as it exists in a specific source system. Each record retains its original identifiers and attributes.
- **Canonical Customer**: Unified representation of a real-world customer, formed by linking related entity records from multiple systems.
- **Mapping**: Approved relationship between an entity record and a canonical customer.
- **Match Suggestion**: System-generated recommendation that two records (or a record and a canonical customer) represent the same real-world entity, accompanied by a confidence score.

## Core Features
### Data Ingestion
- Batch upload of customer data from multiple systems
- Validation and normalization of incoming data
- Support for incremental updates

### Identity Reconciliation
- Automated match suggestions based on similarity scoring
- Manual approval and override workflows
- Support for one-to-many and many-to-one relationships

### Canonical Customer View
- Centralized view of all linked system records
- Visibility into data discrepancies across systems
- Easy navigation between source representations

### Audit & Traceability
- Immutable audit logs for all reconciliation actions
- Before/after snapshots for mapping changes
- Full traceability for compliance and accountability

### Role-Based Access Control (RBAC)
- Fine-grained permissions based on organizational roles
- Separation of duties (e.g., stewards, auditors, analysts)
- Secure access to sensitive reconciliation operations

## Target Users & Roles
- **Data Steward**: Reviews match suggestions, resolves conflicts, maintains data integrity.
- **System Administrator**: Manages source systems and users; configures access permissions.
- **Analyst**: Consumes unified customer data and views reconciliation metrics.
- **Auditor**: Reviews audit logs and ensures compliance and traceability.

## Non-Goals
EntityBridge is **not**:
- A replacement for CRM, ERP, or Logistics systems
- A real-time transactional system
- A master data management (MDM) replacement (though conceptually related)

## Success Metrics
- Reduction in duplicate customer records
- Increase in fully reconciled customer coverage
- Time saved in manual reconciliation
- Accuracy of cross-system reporting
- Audit completeness and traceability

## Portfolio Positioning
EntityBridge demonstrates:
- Enterprise-grade data modeling
- Complex relationship management
- Secure API design
- Explainable data matching logic
- Audit-first system architecture
- Real-world problem solving using Django and REST APIs

## Example Database Schema

### 1. `auth_user` (simplified example)
| id | username | email | role |
| --- | --- | --- | --- |
| u1 | admin | admin@entitybridge.io | Admin |
| u2 | steward | steward@entitybridge.io | Data Steward |
| u3 | auditor | auditor@entitybridge.io | Auditor |

### 2. `source_systems`
| id | key | name | is_active |
| --- | --- | --- | --- |
| s1 | crm | CRM System | true |
| s2 | erp | ERP System | true |
| s3 | logistics | Logistics Platform | true |

### 3. `entity_records`
Customer records as they exist in each system.

| id | system_id | external_id | name_raw | name_norm | email_norm | phone_norm | country_norm |
| --- | --- | --- | --- | --- | --- | --- | --- |
| r1 | s1 (CRM) | CRM-1001 | ACME LTD | acme ltd | info@acme.com | +302101111111 | GR |
| r2 | s2 (ERP) | ERP-7788 | ACME CORPORATION | acme corporation | billing@acme.com | +302101111111 | GR |
| r3 | s3 (LOG) | LOG-55 | ACME LTD (Inactive) | acme ltd inactive |  |  | GR |
| r4 | s1 (CRM) | CRM-2002 | Globex S.A. | globex sa | contact@globex.com | +33123456789 | FR |
| r5 | s2 (ERP) | ERP-9901 | GLOBEX SA | globex sa | accounts@globex.com | +33123456789 | FR |

> These look different, but represent the same real customers.

### 4. `canonical_customers`
Unified “real-world” customers.

| id | display_name | display_name_norm |
| --- | --- | --- |
| c1 | ACME Ltd | acme ltd |
| c2 | Globex S.A. | globex sa |

### 5. `mapping_links`
Approved links between records and canonical customers.

| id | canonical_id | record_id | status | link_type | created_by | created_at |
| --- | --- | --- | --- | --- | --- | --- |
| m1 | c1 (ACME) | r1 (CRM) | approved | identity | u2 | 2024-05-01 |
| m2 | c1 (ACME) | r2 (ERP) | approved | identity | u2 | 2024-05-01 |
| m3 | c1 (ACME) | r3 (LOG) | approved | alias | u2 | 2024-05-02 |
| m4 | c2 (Globex) | r4 (CRM) | approved | identity | u2 | 2024-05-03 |
| m5 | c2 (Globex) | r5 (ERP) | approved | identity | u2 | 2024-05-03 |

> This is the heart of EntityBridge.

### 6. `match_suggestions`
System-generated match candidates before approval.

| id | record_id | candidate_canonical_id | score | reasons | status |
| --- | --- | --- | --- | --- | --- |
| ms1 | r2 (ERP ACME) | c1 (ACME) | 94.2 | { "name_similarity": 0.92, "phone_match": true, "country_match": true } | accepted |
| ms2 | r3 (LOG ACME) | c1 (ACME) | 81.6 | { "name_similarity": 0.88, "country_match": true } | accepted |
| ms3 | r5 (ERP Globex) | c2 (Globex) | 96.1 | { "name_similarity": 0.95, "phone_match": true } | accepted |
| ms4 | r1 (CRM ACME) | c2 (Globex) | 22.4 | { "name_similarity": 0.31 } | rejected |

> This provides a suggestions inbox for demos.

### 7. `audit_events`
Immutable audit trail.

| id | actor_user_id | action | entity_type | entity_id | before | after | created_at |
| --- | --- | --- | --- | --- | --- | --- | --- |
| a1 | u2 | record.ingested | entity_record | r1 | null | { "external_id": "CRM-1001" } | 2024-05-01 |
| a2 | u2 | suggestion.accepted | match_suggestion | ms1 | { "status": "pending" } | { "status": "accepted" } | 2024-05-01 |
| a3 | u2 | mapping.created | mapping_link | m2 | null | { "canonical_id": "c1", "record_id": "r2" } | 2024-05-01 |
| a4 | u3 | audit.viewed | mapping_link | m2 | null | null | 2024-05-10 |

> This is gold for compliance storytelling.

## Project Structure
- `backend/`: Django project configured for PostgreSQL and ready for API development.
- `frontend/`: React + Vite single-page application scaffold for steward/analyst experiences.
- `.gitignore`: Shared ignores for Python, Django, and React artifacts.

## Backend Setup (Django + PostgreSQL)
1. Ensure PostgreSQL is running and reachable. The default configuration expects:
   - `POSTGRES_DB=entitybridge`
   - `POSTGRES_USER=postgres`
   - `POSTGRES_PASSWORD=postgres`
   - `POSTGRES_HOST=localhost`
   - `POSTGRES_PORT=5432`
   Adjust these via environment variables as needed.
2. Install dependencies:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```
3. Run migrations and start the server:
   ```bash
   python manage.py migrate
   python manage.py runserver
   ```
4. Verify health:
   - Navigate to `http://localhost:8000/health/` for a JSON health response.

## Frontend Setup (React + Vite)
1. Install dependencies:
   ```bash
   cd frontend
   npm install
   ```
2. Start the dev server:
   ```bash
   npm run dev
   ```
3. Open the app at the URL printed by Vite (default `http://localhost:5173`).

## Next Steps
- Extend the Django API with models for source systems, entity records, canonical customers, mappings, match suggestions, and audit events.
- Connect the React frontend to the Django API for steward workflows, match review, and reconciliation dashboards.
- Add authentication/authorization and production-ready settings for deployments.
