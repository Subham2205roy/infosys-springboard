"""Visual Web UI views for Plans, Customers, Subscriptions, and Invoices."""

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/ui", tags=["Web UI Dashboards"])


@router.get("/plans", response_class=HTMLResponse)
def plans_ui_page():
    """Visual Plan Management Dashboard with creation modal, cards, and archive actions."""
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Plans Management - SaaS Billing</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css" rel="stylesheet">
        <style>
            body { background-color: #f8fafc; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
            .sidebar { min-height: 100vh; background-color: #0f172a; color: #94a3b8; }
            .sidebar .nav-link { color: #94a3b8; padding: 12px 20px; font-weight: 500; border-radius: 8px; margin-bottom: 6px; }
            .sidebar .nav-link.active, .sidebar .nav-link:hover { color: #fff; background-color: #1e293b; }
            .plan-card { border-radius: 16px; border: none; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); transition: transform 0.2s; }
            .plan-card:hover { transform: translateY(-4px); box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1); }
        </style>
    </head>
    <body>
        <div class="container-fluid">
            <div class="row">
                <!-- Sidebar -->
                <nav class="col-md-3 col-lg-2 d-md-block sidebar p-3 collapse d-md-block">
                    <div class="d-flex align-items-center mb-4 px-2 pt-2">
                        <i class="bi bi-wallet2 text-primary fs-3 me-2"></i>
                        <h5 class="text-white fw-bold m-0">SaaS Billing</h5>
                    </div>
                    <ul class="nav flex-column">
                        <li class="nav-item"><a class="nav-link" href="/"><i class="bi bi-receipt me-2"></i> Invoices</a></li>
                        <li class="nav-item"><a class="nav-link active" href="/ui/plans"><i class="bi bi-box me-2"></i> Plans</a></li>
                        <li class="nav-item"><a class="nav-link" href="/ui/customers"><i class="bi bi-people me-2"></i> Customers</a></li>
                        <li class="nav-item"><a class="nav-link" href="/ui/subscriptions"><i class="bi bi-repeat me-2"></i> Subscriptions</a></li>
                        <li class="nav-item"><a class="nav-link" href="/docs" target="_blank"><i class="bi bi-code-slash me-2"></i> Swagger Docs</a></li>
                        <li class="nav-item"><a class="nav-link" href="/signin"><i class="bi bi-box-arrow-in-right me-2"></i> Sign In</a></li>
                    </ul>
                </nav>

                <!-- Main Content -->
                <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
                    <div class="d-flex justify-content-between flex-wrap flex-md-nowrap align-items-center pb-3 mb-4 border-bottom">
                        <div>
                            <h2 class="h3 fw-bold text-dark mb-1">Subscription Plans</h2>
                            <p class="text-muted m-0">Define pricing tiers, trial days, and entitlements.</p>
                        </div>
                        <button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#createPlanModal">
                            <i class="bi bi-plus-circle me-1"></i> Create New Plan
                        </button>
                    </div>

                    <!-- Plans Grid -->
                    <div class="row g-4" id="plansGrid">
                        <div class="col-12 text-center py-5 text-muted">Loading plans...</div>
                    </div>
                </main>
            </div>
        </div>

        <!-- Create Plan Modal -->
        <div class="modal fade" id="createPlanModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content rounded-4 border-0 shadow">
                    <div class="modal-header border-bottom">
                        <h5 class="modal-title fw-bold">Create Subscription Plan</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <form id="createPlanForm">
                        <div class="modal-body p-4">
                            <div class="mb-3">
                                <label class="form-label">Plan Name</label>
                                <input type="text" id="planName" class="form-control" required placeholder="Growth Pro">
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Plan Code (Unique)</label>
                                <input type="text" id="planCode" class="form-control" required placeholder="growth-pro">
                            </div>
                            <div class="row">
                                <div class="col-6 mb-3">
                                    <label class="form-label">Price ($)</label>
                                    <input type="number" step="0.01" id="planPrice" class="form-control" required placeholder="49.00">
                                </div>
                                <div class="col-6 mb-3">
                                    <label class="form-label">Billing Interval</label>
                                    <select id="planInterval" class="form-select">
                                        <option value="monthly">Monthly</option>
                                        <option value="annual">Annual</option>
                                    </select>
                                </div>
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Trial Period Days</label>
                                <input type="number" id="planTrial" class="form-control" value="14">
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Description</label>
                                <textarea id="planDesc" class="form-control" rows="2" placeholder="Plan highlights..."></textarea>
                            </div>
                        </div>
                        <div class="modal-footer border-top">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                            <button type="submit" class="btn btn-primary">Create Plan</button>
                        </div>
                    </form>
                </div>
            </div>
        </div>

        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
        <script>
            document.addEventListener('DOMContentLoaded', loadPlans);

            async function loadPlans() {
                try {
                    const res = await fetch('/api/v1/plans?include_archived=true');
                    const plans = await res.json();
                    const grid = document.getElementById('plansGrid');
                    if (!plans || plans.length === 0) {
                        grid.innerHTML = '<div class="col-12 text-center py-5 text-muted">No plans created yet.</div>';
                        return;
                    }
                    grid.innerHTML = plans.map(p => `
                        <div class="col-md-4">
                            <div class="card plan-card p-4 h-100 bg-white ${p.is_archived ? 'opacity-75' : ''}">
                                <div class="d-flex justify-content-between align-items-center mb-2">
                                    <h4 class="fw-bold mb-0">${p.name}</h4>
                                    <span class="badge ${p.is_archived ? 'bg-secondary' : 'bg-primary'}">${p.is_archived ? 'Archived' : p.billing_interval}</span>
                                </div>
                                <p class="text-muted small">${p.description || 'Full-featured tier.'}</p>
                                <h2 class="fw-bold text-dark my-3">$${parseFloat(p.price).toFixed(2)} <span class="text-muted fs-6 fw-normal">/${p.billing_interval === 'monthly' ? 'mo' : 'yr'}</span></h2>
                                <ul class="list-unstyled text-muted small mb-4">
                                    <li><i class="bi bi-check2 text-success me-2"></i> ${p.trial_period_days} Days Free Trial</li>
                                    <li><i class="bi bi-check2 text-success me-2"></i> Code: <code>${p.code}</code></li>
                                </ul>
                                <div class="mt-auto">
                                    ${p.is_archived ? '' : `<button class="btn btn-sm btn-outline-danger w-100" onclick="archivePlan(${p.id})"><i class="bi bi-archive me-1"></i> Archive Plan</button>`}
                                </div>
                            </div>
                        </div>
                    `).join('');
                } catch(e) {
                    console.error(e);
                }
            }

            document.getElementById('createPlanForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const res = await fetch('/api/v1/plans/', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        name: document.getElementById('planName').value,
                        code: document.getElementById('planCode').value,
                        price: parseFloat(document.getElementById('planPrice').value),
                        billing_interval: document.getElementById('planInterval').value,
                        trial_period_days: parseInt(document.getElementById('planTrial').value) || 0,
                        description: document.getElementById('planDesc').value,
                    })
                });
                if (res.ok) {
                    bootstrap.Modal.getInstance(document.getElementById('createPlanModal')).hide();
                    loadPlans();
                } else {
                    const data = await res.json();
                    alert(data.detail || 'Plan creation failed');
                }
            });

            async function archivePlan(id) {
                if (!confirm('Are you sure you want to archive this plan?')) return;
                await fetch(`/api/v1/plans/${id}/archive`, {method: 'POST'});
                loadPlans();
            }
        </script>
    </body>
    </html>
    """)


@router.get("/customers", response_class=HTMLResponse)
def customers_ui_page():
    """Visual Customer Management Dashboard with customer table and creation modal."""
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Customer Management - SaaS Billing</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css" rel="stylesheet">
        <style>
            body { background-color: #f8fafc; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
            .sidebar { min-height: 100vh; background-color: #0f172a; color: #94a3b8; }
            .sidebar .nav-link { color: #94a3b8; padding: 12px 20px; font-weight: 500; border-radius: 8px; margin-bottom: 6px; }
            .sidebar .nav-link.active, .sidebar .nav-link:hover { color: #fff; background-color: #1e293b; }
            .table-card { border-radius: 16px; border: none; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); }
        </style>
    </head>
    <body>
        <div class="container-fluid">
            <div class="row">
                <!-- Sidebar -->
                <nav class="col-md-3 col-lg-2 d-md-block sidebar p-3 collapse d-md-block">
                    <div class="d-flex align-items-center mb-4 px-2 pt-2">
                        <i class="bi bi-wallet2 text-primary fs-3 me-2"></i>
                        <h5 class="text-white fw-bold m-0">SaaS Billing</h5>
                    </div>
                    <ul class="nav flex-column">
                        <li class="nav-item"><a class="nav-link" href="/"><i class="bi bi-receipt me-2"></i> Invoices</a></li>
                        <li class="nav-item"><a class="nav-link" href="/ui/plans"><i class="bi bi-box me-2"></i> Plans</a></li>
                        <li class="nav-item"><a class="nav-link active" href="/ui/customers"><i class="bi bi-people me-2"></i> Customers</a></li>
                        <li class="nav-item"><a class="nav-link" href="/ui/subscriptions"><i class="bi bi-repeat me-2"></i> Subscriptions</a></li>
                        <li class="nav-item"><a class="nav-link" href="/docs" target="_blank"><i class="bi bi-code-slash me-2"></i> Swagger Docs</a></li>
                        <li class="nav-item"><a class="nav-link" href="/signin"><i class="bi bi-box-arrow-in-right me-2"></i> Sign In</a></li>
                    </ul>
                </nav>

                <!-- Main Content -->
                <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
                    <div class="d-flex justify-content-between flex-wrap flex-md-nowrap align-items-center pb-3 mb-4 border-bottom">
                        <div>
                            <h2 class="h3 fw-bold text-dark mb-1">Customer Accounts</h2>
                            <p class="text-muted m-0">View profiles, companies, and create SaaS customer accounts.</p>
                        </div>
                        <button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#createCustomerModal">
                            <i class="bi bi-person-plus me-1"></i> Add Customer
                        </button>
                    </div>

                    <!-- Customers Table -->
                    <div class="card table-card bg-white overflow-hidden">
                        <div class="table-responsive">
                            <table class="table table-hover align-middle mb-0">
                                <thead class="table-light">
                                    <tr>
                                        <th class="ps-3">ID</th>
                                        <th>Name</th>
                                        <th>Email</th>
                                        <th>Company</th>
                                        <th>Currency</th>
                                        <th>Created Date</th>
                                    </tr>
                                </thead>
                                <tbody id="customersTableBody">
                                    <tr><td colspan="6" class="text-center py-4 text-muted">Loading customers...</td></tr>
                                </tbody>
                            </table>
                        </div>
                    </div>
                </main>
            </div>
        </div>

        <!-- Add Customer Modal -->
        <div class="modal fade" id="createCustomerModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content rounded-4 border-0 shadow">
                    <div class="modal-header border-bottom">
                        <h5 class="modal-title fw-bold">Add Customer Profile</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <form id="createCustomerForm">
                        <div class="modal-body p-4">
                            <div class="mb-3">
                                <label class="form-label">Full Name</label>
                                <input type="text" id="custName" class="form-control" required placeholder="Sarah Connor">
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Email Address</label>
                                <input type="email" id="custEmail" class="form-control" required placeholder="sarah@cyberdyne.com">
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Company Name</label>
                                <input type="text" id="custCompany" class="form-control" placeholder="Cyberdyne Systems">
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Currency</label>
                                <select id="custCurrency" class="form-select">
                                    <option value="USD">USD ($)</option>
                                    <option value="EUR">EUR (€)</option>
                                    <option value="GBP">GBP (£)</option>
                                    <option value="INR">INR (₹)</option>
                                </select>
                            </div>
                        </div>
                        <div class="modal-footer border-top">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                            <button type="submit" class="btn btn-primary">Save Customer</button>
                        </div>
                    </form>
                </div>
            </div>
        </div>

        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
        <script>
            document.addEventListener('DOMContentLoaded', loadCustomers);

            async function loadCustomers() {
                try {
                    const res = await fetch('/api/v1/customers');
                    const customers = await res.json();
                    const tbody = document.getElementById('customersTableBody');
                    if (!customers || customers.length === 0) {
                        tbody.innerHTML = '<tr><td colspan="6" class="text-center py-4 text-muted">No customers registered yet.</td></tr>';
                        return;
                    }
                    tbody.innerHTML = customers.map(c => `
                        <tr>
                            <td class="fw-bold ps-3">#${c.id}</td>
                            <td class="fw-semibold text-dark">${c.name}</td>
                            <td>${c.email}</td>
                            <td>${c.company || '-'}</td>
                            <td><span class="badge bg-light text-dark border">${c.currency}</span></td>
                            <td>${c.created_at ? c.created_at.substring(0, 10) : '-'}</td>
                        </tr>
                    `).join('');
                } catch(e) {
                    console.error(e);
                }
            }

            document.getElementById('createCustomerForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const res = await fetch('/api/v1/customers', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        name: document.getElementById('custName').value,
                        email: document.getElementById('custEmail').value,
                        company: document.getElementById('custCompany').value,
                        currency: document.getElementById('custCurrency').value,
                    })
                });
                if (res.ok) {
                    bootstrap.Modal.getInstance(document.getElementById('createCustomerModal')).hide();
                    loadCustomers();
                } else {
                    const data = await res.json();
                    alert(data.detail || 'Customer creation failed');
                }
            });
        </script>
    </body>
    </html>
    """)


@router.get("/subscriptions", response_class=HTMLResponse)
def subscriptions_ui_page():
    """Visual Subscription Operations Dashboard: create subscription, pause, resume, cancel, proration change."""
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Subscriptions Management - SaaS Billing</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css" rel="stylesheet">
        <style>
            body { background-color: #f8fafc; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
            .sidebar { min-height: 100vh; background-color: #0f172a; color: #94a3b8; }
            .sidebar .nav-link { color: #94a3b8; padding: 12px 20px; font-weight: 500; border-radius: 8px; margin-bottom: 6px; }
            .sidebar .nav-link.active, .sidebar .nav-link:hover { color: #fff; background-color: #1e293b; }
            .table-card { border-radius: 16px; border: none; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); }
            .badge-active { background-color: #dcfce7; color: #15803d; }
            .badge-trial { background-color: #e0f2fe; color: #0369a1; }
            .badge-paused { background-color: #fef3c7; color: #b45309; }
            .badge-cancelled { background-color: #fee2e2; color: #b91c1c; }
        </style>
    </head>
    <body>
        <div class="container-fluid">
            <div class="row">
                <!-- Sidebar -->
                <nav class="col-md-3 col-lg-2 d-md-block sidebar p-3 collapse d-md-block">
                    <div class="d-flex align-items-center mb-4 px-2 pt-2">
                        <i class="bi bi-wallet2 text-primary fs-3 me-2"></i>
                        <h5 class="text-white fw-bold m-0">SaaS Billing</h5>
                    </div>
                    <ul class="nav flex-column">
                        <li class="nav-item"><a class="nav-link" href="/"><i class="bi bi-receipt me-2"></i> Invoices</a></li>
                        <li class="nav-item"><a class="nav-link" href="/ui/plans"><i class="bi bi-box me-2"></i> Plans</a></li>
                        <li class="nav-item"><a class="nav-link" href="/ui/customers"><i class="bi bi-people me-2"></i> Customers</a></li>
                        <li class="nav-item"><a class="nav-link active" href="/ui/subscriptions"><i class="bi bi-repeat me-2"></i> Subscriptions</a></li>
                        <li class="nav-item"><a class="nav-link" href="/docs" target="_blank"><i class="bi bi-code-slash me-2"></i> Swagger Docs</a></li>
                        <li class="nav-item"><a class="nav-link" href="/signin"><i class="bi bi-box-arrow-in-right me-2"></i> Sign In</a></li>
                    </ul>
                </nav>

                <!-- Main Content -->
                <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
                    <div class="d-flex justify-content-between flex-wrap flex-md-nowrap align-items-center pb-3 mb-4 border-bottom">
                        <div>
                            <h2 class="h3 fw-bold text-dark mb-1">Subscription Lifecycles</h2>
                            <p class="text-muted m-0">Monitor state transitions (Trial, Active, Paused, Cancelled) and execute operations.</p>
                        </div>
                        <button class="btn btn-primary" data-bs-toggle="modal" data-bs-target="#createSubModal">
                            <i class="bi bi-plus-circle me-1"></i> New Subscription
                        </button>
                    </div>

                    <!-- Subscriptions Table -->
                    <div class="card table-card bg-white overflow-hidden">
                        <div class="table-responsive">
                            <table class="table table-hover align-middle mb-0">
                                <thead class="table-light">
                                    <tr>
                                        <th class="ps-3">Sub #</th>
                                        <th>Customer ID</th>
                                        <th>Plan ID</th>
                                        <th>Status</th>
                                        <th>Renewal Date</th>
                                        <th>End-Period Cancel</th>
                                        <th class="text-end pe-3">Actions</th>
                                    </tr>
                                </thead>
                                <tbody id="subTableBody">
                                    <tr><td colspan="7" class="text-center py-4 text-muted">Loading subscriptions...</td></tr>
                                </tbody>
                            </table>
                        </div>
                    </div>
                </main>
            </div>
        </div>

        <!-- Create Subscription Modal -->
        <div class="modal fade" id="createSubModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content rounded-4 border-0 shadow">
                    <div class="modal-header border-bottom">
                        <h5 class="modal-title fw-bold">Create Subscription</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <form id="createSubForm">
                        <div class="modal-body p-4">
                            <div class="mb-3">
                                <label class="form-label">Customer ID</label>
                                <input type="number" id="subCustId" class="form-control" required placeholder="e.g. 1">
                            </div>
                            <div class="mb-3">
                                <label class="form-label">Plan ID</label>
                                <input type="number" id="subPlanId" class="form-control" required placeholder="e.g. 1">
                            </div>
                            <div class="form-check form-switch mb-3">
                                <input class="form-check-input" type="checkbox" id="subWithTrial" checked>
                                <label class="form-check-label" for="subWithTrial">Start with Trial Period</label>
                            </div>
                        </div>
                        <div class="modal-footer border-top">
                            <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                            <button type="submit" class="btn btn-primary">Subscribe</button>
                        </div>
                    </form>
                </div>
            </div>
        </div>

        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
        <script>
            document.addEventListener('DOMContentLoaded', loadSubscriptions);

            async function loadSubscriptions() {
                try {
                    const res = await fetch('/api/v1/subscriptions');
                    const subs = await res.json();
                    const tbody = document.getElementById('subTableBody');
                    if (!subs || subs.length === 0) {
                        tbody.innerHTML = '<tr><td colspan="7" class="text-center py-4 text-muted">No subscriptions yet.</td></tr>';
                        return;
                    }
                    tbody.innerHTML = subs.map(s => {
                        let badgeClass = 'badge-active';
                        if (s.status === 'trial') badgeClass = 'badge-trial';
                        if (s.status === 'paused') badgeClass = 'badge-paused';
                        if (s.status === 'cancelled') badgeClass = 'badge-cancelled';

                        return `
                            <tr>
                                <td class="fw-bold ps-3">#${s.id}</td>
                                <td>Customer #${s.customer_id}</td>
                                <td>Plan #${s.plan_id}</td>
                                <td><span class="badge ${badgeClass} px-2 py-1">${s.status.toUpperCase()}</span></td>
                                <td>${s.current_period_end ? s.current_period_end.substring(0, 10) : '-'}</td>
                                <td>${s.cancel_at_period_end ? '<span class="badge bg-warning text-dark">Scheduled</span>' : 'No'}</td>
                                <td class="text-end pe-3">
                                    ${s.status === 'active' ? `<button class="btn btn-sm btn-outline-warning me-1" onclick="pauseSub(${s.id})">Pause</button>` : ''}
                                    ${s.status === 'paused' ? `<button class="btn btn-sm btn-outline-success me-1" onclick="resumeSub(${s.id})">Resume</button>` : ''}
                                    ${s.status !== 'cancelled' ? `<button class="btn btn-sm btn-outline-danger" onclick="cancelSub(${s.id})">Cancel</button>` : '<span class="text-muted small">Terminated</span>'}
                                </td>
                            </tr>
                        `;
                    }).join('');
                } catch(e) {
                    console.error(e);
                }
            }

            document.getElementById('createSubForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const res = await fetch('/api/v1/subscriptions', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        customer_id: parseInt(document.getElementById('subCustId').value),
                        plan_id: parseInt(document.getElementById('subPlanId').value),
                        start_with_trial: document.getElementById('subWithTrial').checked,
                    })
                });
                if (res.ok) {
                    bootstrap.Modal.getInstance(document.getElementById('createSubModal')).hide();
                    loadSubscriptions();
                } else {
                    const data = await res.json();
                    alert(data.detail || 'Subscription creation failed');
                }
            });

            async function pauseSub(id) {
                await fetch(`/api/v1/subscriptions/${id}/pause`, {method: 'POST'});
                loadSubscriptions();
            }
            async function resumeSub(id) {
                await fetch(`/api/v1/subscriptions/${id}/resume`, {method: 'POST'});
                loadSubscriptions();
            }
            async function cancelSub(id) {
                if (!confirm('Cancel subscription immediately?')) return;
                await fetch(`/api/v1/subscriptions/${id}/cancel`, {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({immediate: true, reason: 'Cancelled via dashboard'})
                });
                loadSubscriptions();
            }
        </script>
    </body>
    </html>
    """)
