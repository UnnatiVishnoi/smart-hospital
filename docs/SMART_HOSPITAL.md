# SmartHospital — AI-Powered Biomedical Equipment Management

SmartHospital is an extension of the GIMAO CMMS. It adds three modules in a dedicated
Django app (`backend/smart_hospital`) and three Vue 3 views
(`frontend/src/views/SmartHospital/`). Existing equipment, work-order, stock, user
and permission features are unchanged; no existing model or column was renamed.

## Architecture & security

- All new tables are prefixed `gimao_sh_*` and created by
  `backend/smart_hospital/migrations/0001_initial.py`.
- `0002_smart_hospital_permissions.py` adds six `sh:*` permissions and assigns them
  to existing roles without removing existing permissions (148 total).
- Authentication reuses the existing `Authorization: Bearer <token>` middleware.
- Backend permission enforcement lives in `smart_hospital/permissions.py`
  (`require_permissions`, `effective_permissions`, `get_api_user`, `audit_event`).
  Every new endpoint checks permissions server-side in addition to frontend route guards.
- Important operations are recorded in `SmartHospitalAudit` (`gimao_sh_audit`);
  model saves are also covered by the existing `utilisateur.signals.Log` signal.
- No patient data is collected, stored or processed.

## Stage 1 — QR Equipment Tracking

**Models:** `EquipmentQRToken` (one opaque `secrets.token_urlsafe(18)` token per
equipment, never derived from the numeric ID), `EquipmentCalibration` (current
calibration dates/certificate and computed status `valid | due_soon | overdue | unknown`).

**Services:** `smart_hospital/services/qr.py` generates SVG QR codes
(`qrcode`), print-ready HTML labels, department resolution from the location
hierarchy, upcoming preventive maintenance from `Compteur`/`Declencher`/
`PlanMaintenance`, calibration status (explicit record, or fallback to documents
whose name/type contains "calibrat"), and a permission-scoped equipment profile.

**API** (`/api/smart-hospital/`):

| Endpoint | Method | Permission | Purpose |
|---|---|---|---|
| `qr/` | GET | `eq:viewList` | List QR labels (searchable) |
| `qr/<id>/` | GET | `eq:viewList` | Get/create stable token + QR/label URLs |
| `qr/<id>/image/` | GET | `eq:viewList` | Inline SVG QR image |
| `qr/<id>/label/` | GET | `eq:viewList` | Download printable label |
| `qr/print/` | GET | `eq:viewList` | Printable sheet of all labels |
| `qr/lookup/?token=...` | GET | `sh:qr.scan` | Validate token; scoped equipment profile |
| `qr/breakdown-request/` | POST | `di:create` | Create a `DemandeIntervention` from a scan |
| `calibration/<id>/` | GET / PUT / PATCH | `eq:viewList` / `eq:edit` | Read/update calibration |
| `calibration/due/` | GET | `eq:viewList` | Overdue & soon-due calibration reminders |

**Frontend:** `QrTracking.vue` (label table, download/print, calibration editor),
`QrScan.vue` (camera via `BarcodeDetector`, image upload, manual token entry;
mobile-responsive equipment profile with upcoming PM, calibration, history and
breakdown form). QR codes encode `SH_PUBLIC_BASE_URL/qr-scan?token=<token>` when
set, otherwise the request's absolute URL — set `SH_PUBLIC_BASE_URL` to your
Mac's LAN IP (e.g. `http://192.168.1.20`) to let phone cameras reach the app.

## Stage 2 — AI Biomedical Maintenance Assistant

**Models:** `AssistantConversation`, `AssistantMessage` (with `citations` JSON),
`DocumentIndex` (cached extracted text).

**Services:**
- `smart_hospital/services/retrieval.py`: permission-filtered document set
  (`DocumentEquipement`, `PlanMaintenanceDocument`, `BonTravailDocument`), text
  extraction for plain text/CSV/JSON/HTML and PDF (`pypdf`), word-boundary
  chunking, keyword-overlap retrieval with document citations. Unsupported binary
  formats produce metadata-only citations — never fabricated excerpts.
- `smart_hospital/services/ai.py`: builds a bounded, permission-scoped context
  (max `AI_MAX_CONTEXT_CHARS`), calls an OpenAI-compatible chat completions API
  with `AI_TIMEOUT_SECONDS` timeout, and falls back deterministically on any
  error or missing key. Rate limit: `AI_RATE_LIMIT_PER_HOUR` user messages per
  hour (enforced via stored messages, works across multiple workers).
  `safety_guard()` refuses patient diagnosis and autonomous equipment-safety
  approval. The entire database is never sent to the provider.

**API** (`/api/smart-hospital/assistant/`): `status/`, `conversations/`,
`conversations/<id>/messages/`, `query/`, `index-documents/` — all require
`sh:assistant.use`.

**Environment variables** (see `.env.prod.example` and `backend/.env.example`):
`AI_API_KEY` (leave empty for offline mode), `AI_BASE_URL`
(default `https://api.groq.com/openai/v1`), `AI_MODEL`
(default `llama-3.1-8b-instant`), `AI_TIMEOUT_SECONDS`, `AI_RATE_LIMIT_PER_HOUR`,
`AI_MAX_CONTEXT_CHARS`. No API key is hardcoded.

**Frontend:** `AiAssistant.vue` — conversation history, suggested questions,
optional equipment focus, loading indicator, provider badge, clickable source
citations (equipment profiles or uploaded documents), error handling.

## Stage 3 — Predictive Maintenance Intelligence

**Model:** `PredictionSnapshot` (risk score, level, evidence, explanation,
model version, generated date, acknowledgement fields). Old snapshots are kept
as prediction history.

**Service:** `smart_hospital/services/prediction.py` — `statistical-risk-v1.0`,
a transparent 0–100 weighted risk estimate over a configurable 180-day window:

| Component | Max points | Basis |
|---|---|---|
| Failure frequency | 30 | `min(30, 6 × intervention requests in window)` |
| Frequency trend | 20 | recent 30d vs prior window rate ratio ≥1.5 |
| Overdue preventive maintenance | 20 | `min(20, 10 × overdue thresholds)` |
| Current equipment status | 15 | `HORS_SERVICE=15, A_LARRET=12, DEGRADE=7` |
| Cost anomaly | 15 | confirmed consumable cost > mean + 1.5×σ (≥3 samples) |

- Insufficient data (<3 historical events or equipment registered <90 days)
  explicitly returns `risk_score = null` and level `Insufficient data`.
- `estimated_monthly_workload` is the historical monthly average of work orders,
  clearly labelled as an average, not a guaranteed forecast.
- No synthetic training data, no invented accuracy figures, no claim that a
  specific failure will occur.

**API** (`/api/smart-hospital/predictions/`): `overview/`, `equipment/`,
`history/` (`sh:prediction.view`); `run/` (`sh:prediction.run`, 10-minute
cooldown); `acknowledge/` (`sh:prediction.ack`, writes audit event).

**Management command:** `python manage.py run_predictions [--window-days 180] [--force]`.

**Frontend:** `PredictiveMaintenance.vue` (KPI cards, ApexCharts frequency and
cost trends, high-risk equipment with expandable explanations, ranked table with
filters, repeated failure analysis, prediction history, engineer acknowledgement).
`SmartHospitalOverview.vue` adds dashboard quick access, high-risk alerts,
equipment requiring maintenance, calibration reminders and QR shortcut.

## Running locally

```bash
cd ~/Projects/GIMAO
# Optional: add AI_API_KEY to .env.prod and .env to enable Groq (otherwise offline mode)
docker compose -f docker-compose.prod.yml -f docker-compose.en.yml up -d
# Rebuild after code changes:
cd frontend && npm run build && cd ..
docker compose -f docker-compose.prod.yml -f docker-compose.en.yml build backend nginx
docker compose -f docker-compose.prod.yml -f docker-compose.en.yml up -d backend nginx
# Apply new migrations explicitly (also applied automatically on backend start):
docker compose -f docker-compose.prod.yml exec backend python manage.py migrate
# Run the prediction engine from the CLI:
docker compose -f docker-compose.prod.yml exec backend python manage.py run_predictions
# Run automated tests:
docker compose -f docker-compose.prod.yml exec backend pytest -q
cd frontend && NODE_OPTIONS="--localstorage-file=/tmp/vitest-ls" npm run test -- --run
```

Local URLs: `http://localhost` (app), `http://localhost/qr-tracking`,
`http://localhost/qr-scan`, `http://localhost/ai-assistant`,
`http://localhost/predictive-maintenance`.
