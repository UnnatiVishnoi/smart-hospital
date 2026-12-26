# SmartHospital — AI-Powered Biomedical Equipment Management Platform

SmartHospital is a customized evolution of the open-source **GIMAO** CMMS
(Gestion Informatisée de la Maintenance Assistée par Ordinateur), transformed into a
modern healthcare technology platform for biomedical equipment management.

It combines a Django REST backend, a Vue 3 + Vuetify single-page frontend, MariaDB,
and three SmartHospital intelligence modules: **AI Maintenance Assistant**,
**Predictive Maintenance Intelligence**, and **QR Equipment Tracking**.

> **Attribution & licence:** Based on [GIMAO](https://github.com/Aminata11052000/GIMAO)
> by Iban ARANDIA, Eneko ARBELBIDE, Aminata BA, François BARLIC, Gabriel BELTZER,
> Andoni BERHO, Maxime BOURCIEZ, Rafael DUCASSE, Rafael MASSON,
> Alexandre PICOULET-SONDER and Juan David RODRIGUEZ SINCLAIR (UPPA / SIGLIS-UPPA).
> Distributed under **GNU AGPL-3.0** — see [LICENSE](LICENSE), [AUTHORS](AUTHORS) and
> [CONTRIBUTING.md](CONTRIBUTING.md). The original GIMAO documentation is preserved
> in [GUIDE_INSTALLATION.md](GUIDE_INSTALLATION.md) and [docs/](docs/).
>
> The repository's earlier MediServe Django application is preserved in
> [`legacy-mediserve/`](legacy-mediserve/) together with its README and deployment guide.

---

## Features

**Core CMMS (from GIMAO, fully translated to English)**
- Equipment registry with status history, counters, documents, KPIs and Excel import/export
- Intervention requests (DI), work orders (BT), technician assignment and consumable tracking
- Preventive maintenance plans, counter/calendar triggers and cron jobs
- Inventory: consumables, warehouses, stock transfers, suppliers and manufacturers
- Role-based permissions, user management, audit logs, Swagger API documentation
- Self-registration (`/register`) creating a least-privilege Operator account

**SmartHospital modules**
1. **AI Maintenance Assistant** — OpenAI-compatible provider (Groq by default via env),
   deterministic offline fallback, permission-scoped context, retrieval QA over uploaded
   manuals with citations, conversation history, hourly rate limit and safety guard.
2. **Predictive Maintenance Intelligence** — interpretable `statistical-risk-v1.0` risk
   scores, explanations, high-risk ranking, trends, prediction history and engineer
   acknowledgement. No fabricated accuracy or guaranteed failure claims.
3. **QR Equipment Tracking** — stable opaque QR tokens, printable labels, camera/manual
   scanning, mobile equipment profile, calibration tracking and QR breakdown reporting.

**Design:** Deep navy shell with teal/cyan accents, command-centre dashboard,
command-palette search (`⌘K`/`Ctrl+K`), real-data notifications, responsive mobile
navigation, skeleton/empty states and English-only UI copy.

Full module reference: [`docs/SMART_HOSPITAL.md`](docs/SMART_HOSPITAL.md).

---

## Architecture

| Layer | Technology |
|---|---|
| Backend | Python 3.9, Django 4.2, Django REST Framework, drf-yasg, django-crontab |
| Database | MariaDB 10.6 (MySQL-compatible) |
| Frontend | Vue 3, Vuetify 3, Vuex, Vue Router, ApexCharts, vue-cal |
| Web server | Nginx (reverse proxy `/api`, `/media`, `/static`) |
| Containers | Docker + Docker Compose |

---

## Run locally (Docker)

```bash
cp .env.prod.example .env.prod
cp .env.prod .env
# Fill in SECRET_KEY, MYSQL_* and DJANGO_SUPERUSER_* in .env.prod (never commit secrets)
docker compose -f docker-compose.prod.yml up -d --build db backend nginx
```

The app is served at **http://localhost**. The `responsable` (Responsable GMAO)
account is created automatically by `python manage.py init_data` with **no initial
password** — enter `responsable` on the sign-in page and set your own password at
`/set-password`. A Django Admin superuser is created from `DJANGO_SUPERUSER_*`.

For the localized English build from source (used during development):

```bash
cd frontend && npm ci && npm run build && cd ..
docker compose -f docker-compose.prod.yml -f docker-compose.en.yml build backend nginx
docker compose -f docker-compose.prod.yml -f docker-compose.en.yml up -d backend nginx
```

### Environment variables
See [`.env.prod.example`](.env.prod.example), [`backend/.env.example`](backend/.env.example)
and [`docs/SMART_HOSPITAL.md`](docs/SMART_HOSPITAL.md). Never commit `.env`, `.env.prod`,
API keys, tokens or private certificates.

| Variable | Purpose |
|---|---|
| `SECRET_KEY` | Django secret key |
| `DEBUG` | `False` in production |
| `ALLOWED_HOSTS` | Comma-separated hostnames |
| `MYSQL_DATABASE`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_ROOT_PASSWORD` | MariaDB credentials |
| `DJANGO_SUPERUSER_USERNAME/PASSWORD/EMAIL` | Initial Django Admin account |
| `AI_API_KEY`, `AI_BASE_URL`, `AI_MODEL`, `AI_TIMEOUT_SECONDS`, `AI_RATE_LIMIT_PER_HOUR`, `AI_MAX_CONTEXT_CHARS` | Optional AI provider; empty key = offline fallback |
| `SH_PUBLIC_BASE_URL` | Optional public/LAN base URL encoded in QR labels |

---

## Tests

```bash
docker compose -f docker-compose.prod.yml exec backend pytest -q
cd frontend && npm ci && NODE_OPTIONS="--localstorage-file=/tmp/vitest-ls" npm run test -- --run
```

Production build:
```bash
cd frontend && npm run build
```

## Deployment

Render Blueprint and deployment notes are in [`render.yaml`](render.yaml) and
[`docs/RENDER_DEPLOYMENT.md`](docs/RENDER_DEPLOYMENT.md) (when present). Set all
secrets in the hosting provider's dashboard; never commit them.

## Licence

GNU Affero General Public License v3.0 — see [LICENSE](LICENSE).
