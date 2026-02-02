# Medical App Labor — Phase 1: Processing Services

Phase 1 focuses on **business logic and data layer** in Python 3.12. Services act as the internal engine and repository layer. APIs (Phase 2) handle exposure.

## Features

- **Medical Exam Request Processor** — Core logic to process and store medical exam requests.
- **Organization Service** — CRUD and search for organizations (multi-tenant root).
- **Exam Service** — Create, list, update, and soft-delete medical exams; resolves `organization_name` → `organization_id`.
- **Schemas** — Pydantic models for API/serialization aligned with service DTOs.

## Key Technical Guidelines

- **Architecture**: Services handle the "how" (processing); APIs handle the "what" (exposure).
- **Security**: Native SQL with **parameters only**; no string concatenation. Use database-level parameter binding to prevent SQL injection.
- **Multi-tenancy**: `organization_id` must be present in every transaction and query where applicable.
- **Data persistence**: Use parameterized SQL for all database operations.

---

## Project Structure

```
Medical-App-Labor/
├── app/
│   ├── __init__.py
│   ├── config.py              # Environment and DATABASE_URL
│   ├── database.py            # Database connection (psycopg2, RealDictCursor)
│   ├── schemas.py             # Pydantic schemas (Organization, Exam, MedicalExamRequest)
│   ├── medical_exam_request_service.py   # MedicalExamRequestProcessor
│   └── services/
│       ├── __init__.py
│       ├── organization_service.py       # OrganizationService
│       └── exam_service.py               # ExamService
├── queries/
│   ├── organization_tbl.sql   # organizations table (UUID v7)
│   ├── patients_tbl.sql       # patients table
│   ├── medical_exams.sql      # medical_exams table (UUID v7, FK to organizations & patients)
│   └── uuid_v7_function.sql   # UUID v7 support (if required)
├── requirements.txt
├── README.md
└── image.png
```

---

## Setup

- **Python**: 3.12
- **Database**: PostgreSQL (with UUID v7 extension if using `uuid_generate_v7()` in tables)

```bash
# Install dependencies
pip install -r requirements.txt

# Set environment variables (see Configuration)
cp .env.example .env   # if available, then edit .env
```

Remember to run the SQL scripts in `queries/` to create tables (e.g. `organizations`, `patients`, `medical_exams`) before using the services.

---

## Configuration

**`app/config.py`** — Loads from environment (e.g. via `python-dotenv`):

- `DB_HOST`, `DB_PORT`, `DB_USER`, `DB_PASSWORD`, `DB_NAME`
- `DB_TIMEZONE` (default `UTC`)
- `DATABASE_URL` property: `postgresql://{user}:{password}@{host}:{port}/{dbname}`

**`app/database.py`** — Sync database access:

- `db.get_connection()` — Context manager returning a connection with `RealDictCursor`.
- `db.get_organization_id(organization_name)` — Resolves organization name to UUID (returns `Optional[str]`).
- `db.organization_exists(organization_name)` — Returns whether the organization exists.

---

## Services Documentation

### 1. Organization Service (`app/services/organization_service.py`)

Manages organizations (multi-tenant root). Uses native SQL and filters by `deleted_at IS NULL` for soft deletes.

| Method | Description |
|--------|-------------|
| `create(organization: OrganizationCreateDTO)` | Create organization; validates unique CNPJ/EIN. |
| `get_by_id(organization_id: UUID)` | Get by ID; returns `OrganizationDetailDTO` (includes statistics). |
| `get_by_name(name, filter_dto?)` | Search by name with optional pagination. |
| `search_organizations(query, filter_dto?)` | Search by name, address, CNPJ, EIN. |
| `get_all_organizations(filter_dto?)` | List all with pagination. |
| `update(organization_id, organization: OrganizationUpdateDTO)` | Update organization. |
| `delete(organization_id)` | Soft delete (sets `deleted_at`). |
| `get_by_cnpj(cnpj)` / `get_by_ein(ein)` | Lookup by CNPJ or EIN. |
| `validate_cnpj(cnpj)` / `validate_ein(ein)` | Validate format and availability. |
| `deactivate_organization(id, reason?)` / `reactivate_organization(id)` | Deactivate/reactivate. |
| `get_organization_statistics(organization_id)` | Counts for users, doctors, patients, appointments. |

**DTOs**: `OrganizationCreateDTO`, `OrganizationUpdateDTO`, `OrganizationResponseDTO`, `OrganizationDetailDTO`, `OrganizationFilterDTO`, `OrganizationListDTO`.

**Singleton**: `organization_service = OrganizationService()`.

---

### 2. Exam Service (`app/services/exam_service.py`)

Processes and stores **medical exam requests**. Resolves `organization_name` → `organization_id` via DB lookup. All queries are scoped by `organization_id` and exclude soft-deleted rows (`deleted_at IS NULL`).

| Method | Description |
|--------|-------------|
| `create(exam: ExamCreateDTO)` | Create exam; uses `organization_name` and resolves to `organization_id`. |
| `get_by_id(exam_id: UUID, organization_id: UUID)` | Get single exam by ID and organization. |
| `get_by_organization(organization_name: str, status?: str)` | List exams for organization; optional filter by `status`. |
| `update(exam_id, organization_id, exam: ExamUpdateDTO)` | Update exam (only if same organization). |
| `delete(exam_id, organization_id)` | Soft delete (sets `deleted_at`). |

**DTOs**: `ExamCreateDTO` (includes `organization_name`), `ExamUpdateDTO`, `ExamResponseDTO` (includes `organization_id`, `organization_name`).

**Helpers**: `_get_organization_id_by_name(organization_name)`, `_get_organization_name_by_id(organization_id)` for mapping.

**Singleton**: `exam_service = ExamService()`.

---

### 3. Medical Exam Request Processor (`app/medical_exam_request_service.py`)

Higher-level processor for medical exam requests. Uses **Pydantic schemas** from `app.schemas` and delegates persistence to the database layer (`db.create_medical_exam_request`, etc.). All operations require `organization_id`.

**Valid statuses**: `pending`, `scheduled`, `in_progress`, `completed`, `cancelled`.

| Method | Description |
|--------|-------------|
| `create(organization_id: UUID, payload: MedicalExamRequestCreate)` | Create request; validates `exam_type` and `status`. |
| `get_by_id(organization_id, request_id)` | Get request by ID. |
| `list_by_organization(organization_id, filters?: MedicalExamRequestFilters)` | List with optional filters. |
| `update(organization_id, request_id, payload: MedicalExamRequestUpdate)` | Update request. |
| `cancel(organization_id, request_id)` | Cancel request. |
| `complete(organization_id, request_id)` | Mark request complete. |

**Singleton**: `medical_exam_request_processor = MedicalExamRequestProcessor()`.

---

### 4. Schemas (`app/schemas.py`)

Pydantic models for validation and API/serialization, aligned with service DTOs:

- **Organization**: `OrganizationCreate`, `OrganizationUpdate`, `OrganizationResponse`, `OrganizationDetail`, `OrganizationFilter`, `OrganizationList`
- **Exam**: `ExamCreate`, `ExamUpdate`, `ExamResponse`
- **Medical Exam Request**: `MedicalExamRequestCreate`, `MedicalExamRequestUpdate`, `MedicalExamRequestFilters`

Used by `MedicalExamRequestProcessor` and can be used by future API routes.

---

## Database Scripts (`queries/`)

| Script | Description |
|--------|-------------|
| `organization_tbl.sql` | Table `public.organizations` (id with `uuid_generate_v7()`, name, address, cnpj, ein, timestamps, soft delete). |
| `patients_tbl.sql` | Table `public.patients` (id, organization_id, cpf, ssn, name, dob, gender, address, contact, timestamps). |
| `medical_exams.sql` | Table `public.medical_exams`: id (UUID v7), organization_id (FK → organizations), patient_id (FK → patients, ON DELETE SET NULL), exam_type, status, requested_at, notes, created_at, updated_at, deleted_at; indexes on organization_id, status, deleted_at. |
| `uuid_v7_function.sql` | UUID v7 support for PostgreSQL if required by your version. |

Run these in order (e.g. organizations and patients before medical_exams) so foreign keys resolve.

---

## Default Requirements (excerpt)

See `requirements.txt` for full list. Core stack:

- **Runtime**: Python 3.12, FastAPI, uvicorn
- **Database**: psycopg2-binary, SQLAlchemy, alembic
- **Config**: python-dotenv, pydantic, pydantic-settings
- **Development**: pytest, pytest-asyncio

---

## Default Structure (reference)

![alt text](image.png)

---

## Summary

- **OrganizationService**: Full CRUD and search for organizations; soft delete; statistics.
- **ExamService**: Medical exam CRUD with `organization_name` → `organization_id` resolution; soft delete; all queries filtered by `organization_id`.
- **MedicalExamRequestProcessor**: Create/list/update/cancel/complete exam requests using `app.schemas` and the database layer.
- **Schemas**: Pydantic models for Organization, Exam, and Medical Exam Request.

All services use **parameterized SQL** and enforce **multi-tenancy** via `organization_id` where applicable.
