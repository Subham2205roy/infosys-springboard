# SaaS Subscription & Billing Cycle Engine

Comprehensive SaaS subscription management and billing platform built with **FastAPI**, **PostgreSQL**, **SQLAlchemy 2.0**, and **Celery Beat**.

---

## 🎯 Implementation Status Across All Tasks

| Milestone / Task | Feature | Status | Key Endpoints / Components |
| :--- | :--- | :---: | :--- |
| **Task 1: Project Setup** | FastAPI & PostgreSQL ORM | ✅ Complete | Connection pooling, `.env` config, lifespan events, Swagger UI (`/docs`), ReDoc (`/redoc`) |
| **Task 2: Database Design** | Relational Models & Enums | ✅ Complete | `plans`, `customers`, `subscriptions`, `billing_cycles`, `invoices`, `invoice_line_items`, `payments`, `audit_logs`, `users` |
| **Task 3: User Authentication** | JWT Auth & UI Pages | ✅ Complete | `POST /api/v1/auth/signup`, `POST /api/v1/auth/signin`, `GET /api/v1/auth/me`, UI pages: `/signup`, `/signin`, `/home` |
| **Task 4: State Machine** | Lifecycle Transitions | ✅ Complete | Enforces transitions (`trial -> active -> past_due -> cancelled`, `trial -> cancelled`), transition timestamps, audit logging |
| **Task 5: Plan Management** | Plan CRUD & Lifecycle | ✅ Complete | `POST /plans`, `GET /plans`, `GET /plans/{id}`, `PUT /plans/{id}`, `PATCH /plans/{id}/archive`, `DELETE /plans/{id}` |
| **Task 6: Customer Management** | Customer Lifecycle | ✅ Complete | `POST /customers`, `GET /customers`, `GET /customers/{id}`, `PUT /customers/{id}` |
| **Task 7: Subscription Creation** | Customer Subscriptions | ✅ Complete | `POST /subscriptions`: Validates customer & plan, assigns trial days, sets active/trial start and end dates |
| **Task 8: Subscription Ops** | Lifecycle Operations | ✅ Complete | `POST /subscriptions/{id}/change-plan`, `POST /subscriptions/{id}/pause`, `POST /subscriptions/{id}/resume`, `POST /subscriptions/{id}/cancel` |
| **Task 9: Billing Cycle Engine** | Cycle Scheduling & History | ✅ Complete | Monthly & annual interval calculations, history tracking, Celery Beat periodic scheduler |
| **Task 10: Audit Logging** | Immutable Action Trail | ✅ Complete | Automatic event logging for plan created/updated/archived, customer created/updated, subscription created/changed/cancelled |
| **M2 Task 1: Invoicing** | Invoice Generation Engine | ✅ Complete | Unique invoice numbering (`INV-YYYYMM-XXXXXX`), line items (`plan_fee`, `usage_charge`, `proration`, `refund`), tax calculation, `POST /invoices/generate`, `GET /invoices`, `GET /invoices/{id}`, `GET /payments/invoices/{id}/pdf` |
| **M2 UI: Invoices UI** | Web Dashboard | ✅ Complete | `/ui/invoices`: Responsive sidebar, live search by invoice number, status filter (Paid, Open, Draft, Void), invoice item modal, direct PDF download |

---

## 🚀 Running the Application

### 1. Start the FastAPI Web Server
```bash
python run.py
```
- Interactive Swagger API: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- Home Dashboard: [http://127.0.0.1:8000/home](http://127.0.0.1:8000/home)
- Invoices Web UI: [http://127.0.0.1:8000/ui/invoices](http://127.0.0.1:8000/ui/invoices)
- Sign Up: [http://127.0.0.1:8000/signup](http://127.0.0.1:8000/signup)
- Sign In: [http://127.0.0.1:8000/signin](http://127.0.0.1:8000/signin)

### 2. Start Celery Worker & Beat Scheduler
```bash
# Terminal 1: Celery Worker
celery -A app.celery_app worker --loglevel=info

# Terminal 2: Celery Beat Scheduler
celery -A app.celery_app beat --loglevel=info
```

---

## 🧪 Automated Testing
Run the automated test suite across all 23 tests:
```bash
python -m pytest tests/ -v
```
All **23 tests pass**.
