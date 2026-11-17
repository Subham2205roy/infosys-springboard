"""Interactive Web UI Dashboard for Invoice Management with Search, Filters, and PDF Download."""

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(prefix="/ui", tags=["Invoices UI"])


@router.get("/invoices", response_class=HTMLResponse)
def invoices_ui_page():
    """Renders full invoices dashboard with sidebar, live filters, invoice viewer modal, and PDF download."""
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Invoice Management Dashboard</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css" rel="stylesheet">
        <style>
            body { background-color: #f8fafc; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
            .sidebar { min-height: 100vh; background-color: #0f172a; color: #94a3b8; }
            .sidebar .nav-link { color: #94a3b8; padding: 12px 20px; font-weight: 500; border-radius: 8px; margin-bottom: 6px; }
            .sidebar .nav-link.active, .sidebar .nav-link:hover { color: #fff; background-color: #1e293b; }
            .badge-paid { background-color: #dcfce7; color: #15803d; font-weight: 600; }
            .badge-open { background-color: #fee2e2; color: #b91c1c; font-weight: 600; }
            .badge-draft { background-color: #f1f5f9; color: #475569; font-weight: 600; }
            .badge-void { background-color: #e2e8f0; color: #64748b; font-weight: 600; }
            .table-hover tbody tr:hover { background-color: #f1f5f9; cursor: pointer; }
            .stat-card { border-radius: 16px; border: none; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); }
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
                        <li class="nav-item"><a class="nav-link" href="/"><i class="bi bi-house-door me-2"></i> Home Dashboard</a></li>
                        <li class="nav-item"><a class="nav-link active" href="/ui/invoices"><i class="bi bi-receipt me-2"></i> Invoices</a></li>
                        <li class="nav-item"><a class="nav-link" href="/docs" target="_blank"><i class="bi bi-code-slash me-2"></i> Swagger Docs</a></li>
                        <li class="nav-item"><a class="nav-link" href="/signin"><i class="bi bi-box-arrow-in-right me-2"></i> Sign In</a></li>
                        <li class="nav-item"><a class="nav-link" href="/signup"><i class="bi bi-person-plus me-2"></i> Sign Up</a></li>
                    </ul>
                </nav>

                <!-- Main Content -->
                <main class="col-md-9 ms-sm-auto col-lg-10 px-md-4 py-4">
                    <div class="d-flex justify-content-between flex-wrap flex-md-nowrap align-items-center pb-3 mb-4 border-bottom">
                        <div>
                            <h2 class="h3 fw-bold text-dark mb-1">Invoice Management</h2>
                            <p class="text-muted m-0">Live billing cycles, line item inspection, search, filters & PDF downloads.</p>
                        </div>
                        <div class="btn-toolbar mb-2 mb-md-0">
                            <button class="btn btn-primary" onclick="loadInvoices()"><i class="bi bi-arrow-clockwise me-1"></i> Refresh Data</button>
                        </div>
                    </div>

                    <!-- Metrics Overview Row -->
                    <div class="row g-3 mb-4">
                        <div class="col-md-4">
                            <div class="card stat-card p-3 bg-white">
                                <span class="text-muted small fw-semibold">TOTAL INVOICES</span>
                                <h3 class="fw-bold text-dark mt-1" id="metricTotal">0</h3>
                            </div>
                        </div>
                        <div class="col-md-4">
                            <div class="card stat-card p-3 bg-white">
                                <span class="text-muted small fw-semibold">PAID REVENUE</span>
                                <h3 class="fw-bold text-success mt-1" id="metricPaid">$0.00</h3>
                            </div>
                        </div>
                        <div class="col-md-4">
                            <div class="card stat-card p-3 bg-white">
                                <span class="text-muted small fw-semibold">OPEN / UNPAID</span>
                                <h3 class="fw-bold text-danger mt-1" id="metricOpen">$0.00</h3>
                            </div>
                        </div>
                    </div>

                    <!-- Search & Filter Controls -->
                    <div class="card stat-card bg-white p-3 mb-4">
                        <div class="row g-3 align-items-center">
                            <div class="col-md-5">
                                <div class="input-group">
                                    <span class="input-group-text bg-light border-end-0"><i class="bi bi-search text-muted"></i></span>
                                    <input type="text" id="searchInput" class="form-control border-start-0 bg-light" placeholder="Search Invoice Number (e.g. INV-202611)...">
                                </div>
                            </div>
                            <div class="col-md-4">
                                <select id="statusFilter" class="form-select bg-light">
                                    <option value="">All Statuses (Paid & Unpaid)</option>
                                    <option value="PAID">Paid</option>
                                    <option value="OPEN">Open (Unpaid)</option>
                                    <option value="DRAFT">Draft</option>
                                    <option value="VOID">Void</option>
                                </select>
                            </div>
                            <div class="col-md-3 text-end">
                                <span class="badge bg-secondary px-3 py-2" id="resultCount">Showing invoices</span>
                            </div>
                        </div>
                    </div>

                    <!-- Invoices Table -->
                    <div class="card stat-card bg-white overflow-hidden">
                        <div class="table-responsive">
                            <table class="table table-hover align-middle mb-0">
                                <thead class="table-light">
                                    <tr>
                                        <th class="ps-3">Invoice #</th>
                                        <th>Customer</th>
                                        <th>Date</th>
                                        <th>Due Date</th>
                                        <th>Total Amount</th>
                                        <th>Status</th>
                                        <th class="text-end pe-3">Actions</th>
                                    </tr>
                                </thead>
                                <tbody id="invoiceTableBody">
                                    <tr><td colspan="7" class="text-center py-4 text-muted">Loading invoices...</td></tr>
                                </tbody>
                            </table>
                        </div>
                    </div>
                </main>
            </div>
        </div>

        <!-- Invoice Details Modal -->
        <div class="modal fade" id="invoiceModal" tabindex="-1">
            <div class="modal-dialog modal-lg">
                <div class="modal-content rounded-4 border-0 shadow">
                    <div class="modal-header border-bottom">
                        <h5 class="modal-title fw-bold" id="modalInvoiceTitle">Invoice Details</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body p-4" id="modalInvoiceBody">
                        Loading...
                    </div>
                    <div class="modal-footer border-top">
                        <a id="modalPdfBtn" href="#" class="btn btn-outline-danger me-auto"><i class="bi bi-file-earmark-pdf me-1"></i> Download PDF</a>
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Close</button>
                    </div>
                </div>
            </div>
        </div>

        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
        <script>
            let modalInstance;
            document.addEventListener('DOMContentLoaded', () => {
                modalInstance = new bootstrap.Modal(document.getElementById('invoiceModal'));
                loadInvoices();
                document.getElementById('searchInput').addEventListener('input', debounce(loadInvoices, 300));
                document.getElementById('statusFilter').addEventListener('change', loadInvoices);
            });

            function debounce(func, wait) {
                let timeout;
                return function(...args) {
                    clearTimeout(timeout);
                    timeout = setTimeout(() => func.apply(this, args), wait);
                };
            }

            async function loadInvoices() {
                const search = document.getElementById('searchInput').value.trim();
                const status = document.getElementById('statusFilter').value;
                let url = '/api/v1/invoices?';
                if (search) url += `search=${encodeURIComponent(search)}&`;
                if (status) url += `status_filter=${encodeURIComponent(status)}&`;

                try {
                    const res = await fetch(url);
                    const list = await res.json();
                    renderTable(list);
                    updateMetrics(list);
                } catch (e) {
                    document.getElementById('invoiceTableBody').innerHTML = '<tr><td colspan="7" class="text-center text-danger py-4">Failed to load invoices</td></tr>';
                }
            }

            function updateMetrics(list) {
                if (!list) return;
                document.getElementById('metricTotal').textContent = list.length;
                const paidSum = list.filter(i => i.status.toLowerCase() === 'paid').reduce((acc, i) => acc + parseFloat(i.total_amount), 0);
                const openSum = list.filter(i => i.status.toLowerCase() === 'open').reduce((acc, i) => acc + parseFloat(i.total_amount), 0);
                document.getElementById('metricPaid').textContent = `$${paidSum.toFixed(2)}`;
                document.getElementById('metricOpen').textContent = `$${openSum.toFixed(2)}`;
                document.getElementById('resultCount').textContent = `${list.length} invoices found`;
            }

            function renderTable(invoices) {
                const tbody = document.getElementById('invoiceTableBody');
                if (!invoices || invoices.length === 0) {
                    tbody.innerHTML = '<tr><td colspan="7" class="text-center py-4 text-muted">No invoices found.</td></tr>';
                    return;
                }

                tbody.innerHTML = invoices.map(inv => `
                    <tr>
                        <td class="fw-bold ps-3">${inv.invoice_number}</td>
                        <td>Customer #${inv.customer_id}</td>
                        <td>${inv.created_at ? inv.created_at.substring(0, 10) : '-'}</td>
                        <td>${inv.due_date ? inv.due_date.substring(0, 10) : '-'}</td>
                        <td class="fw-semibold">${inv.currency} ${parseFloat(inv.total_amount).toFixed(2)}</td>
                        <td>
                            <span class="badge ${inv.status.toLowerCase() === 'paid' ? 'badge-paid' : 'badge-open'} px-2 py-1">
                                ${inv.status.toUpperCase()}
                            </span>
                        </td>
                        <td class="text-end pe-3">
                            <button class="btn btn-sm btn-outline-primary me-1" onclick="viewInvoice(${inv.id})"><i class="bi bi-eye"></i> View</button>
                            <a class="btn btn-sm btn-outline-danger" href="/api/v1/payments/invoices/${inv.id}/pdf"><i class="bi bi-download"></i> PDF</a>
                        </td>
                    </tr>
                `).join('');
            }

            async function viewInvoice(id) {
                const res = await fetch(`/api/v1/payments/invoices/${id}/detailed`);
                if (!res.ok) return alert('Failed to fetch invoice details');
                const inv = await res.json();

                document.getElementById('modalInvoiceTitle').textContent = `Invoice ${inv.invoice_number}`;
                document.getElementById('modalPdfBtn').href = `/api/v1/payments/invoices/${inv.id}/pdf`;

                let lineItemsHtml = (inv.line_items || []).map(li => `
                    <tr>
                        <td>${li.description}</td>
                        <td><span class="badge bg-secondary">${li.item_type}</span></td>
                        <td>${li.quantity}</td>
                        <td>${inv.currency} ${parseFloat(li.unit_price).toFixed(2)}</td>
                        <td class="text-end fw-semibold">${inv.currency} ${parseFloat(li.amount).toFixed(2)}</td>
                    </tr>
                `).join('');

                document.getElementById('modalInvoiceBody').innerHTML = `
                    <div class="row mb-3">
                        <div class="col-6">
                            <p class="mb-1 text-muted">Customer ID: <strong>#${inv.customer_id}</strong></p>
                            <p class="mb-1 text-muted">Created Date: <strong>${inv.created_at.substring(0, 10)}</strong></p>
                        </div>
                        <div class="col-6 text-end">
                            <p class="mb-1 text-muted">Status: <span class="badge ${inv.status === 'paid' ? 'badge-paid' : 'badge-open'}">${inv.status.toUpperCase()}</span></p>
                            <p class="mb-1 text-muted">Due Date: <strong>${inv.due_date.substring(0, 10)}</strong></p>
                        </div>
                    </div>
                    <table class="table table-sm table-bordered mt-2">
                        <thead class="table-light">
                            <tr><th>Description</th><th>Type</th><th>Qty</th><th>Unit</th><th class="text-end">Amount</th></tr>
                        </thead>
                        <tbody>${lineItemsHtml}</tbody>
                        <tfoot>
                            <tr><td colspan="4" class="text-end">Subtotal:</td><td class="text-end fw-semibold">${inv.currency} ${parseFloat(inv.subtotal).toFixed(2)}</td></tr>
                            <tr><td colspan="4" class="text-end">Tax (${(inv.tax_rate*100).toFixed(1)}%):</td><td class="text-end">${inv.currency} ${parseFloat(inv.tax).toFixed(2)}</td></tr>
                            <tr class="table-active"><td colspan="4" class="text-end fw-bold">Total:</td><td class="text-end fw-bold">${inv.currency} ${parseFloat(inv.total_amount).toFixed(2)}</td></tr>
                        </tfoot>
                    </table>
                `;
                modalInstance.show();
            }
        </script>
    </body>
    </html>
    """)
