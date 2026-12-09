"""Unified Visual Command Center Dashboard for Apex Ledger (SaaS Billing, Subscriptions, and Invoices)."""

from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter(tags=["Dashboard UI"])


@router.get("/dashboard", response_class=HTMLResponse)
@router.get("/ui/dashboard", response_class=HTMLResponse)
def dashboard_page():
    """Renders the Apex Ledger Command Center Dashboard with full API integration and data isolation."""
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Apex Ledger · Billing &amp; Subscriptions Dashboard</title>
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css" rel="stylesheet">
        <style>
            :root {
                --primary: #4f46e5;
                --primary-hover: #4338ca;
                --primary-soft: #eef2ff;
                --bg-canvas: #f5f8fe;
                --navy-dark: #131b2e;
                --navy-darker: #0d1322;
                --text-main: #0f172a;
                --text-muted: #64748b;
                --border-subtle: #e2e8f0;
                --accent-green: #10b981;
                --accent-green-bg: #ecfdf5;
                --accent-red: #dc2626;
                --accent-red-bg: #fef2f2;
            }

            * { box-sizing: border-box; }

            body {
                background-color: var(--bg-canvas);
                font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                color: var(--text-main);
                -webkit-font-smoothing: antialiased;
                margin: 0;
            }

            /* Layout Shell */
            .app-shell {
                display: flex;
                min-height: 100vh;
            }

            /* White Left Sidebar */
            .sidebar {
                width: 248px;
                flex-shrink: 0;
                background: #ffffff;
                border-right: 1px solid var(--border-subtle);
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                padding: 22px 16px;
                position: sticky;
                top: 0;
                height: 100vh;
                z-index: 100;
            }

            .brand-logo {
                display: flex;
                align-items: center;
                gap: 10px;
                text-decoration: none;
                color: var(--text-main);
                font-weight: 800;
                font-size: 18px;
                letter-spacing: -0.025em;
                padding: 4px 8px;
                margin-bottom: 24px;
            }

            .logo-icon {
                width: 32px;
                height: 32px;
                background: linear-gradient(135deg, #4f46e5, #6366f1);
                border-radius: 9px;
                display: flex;
                align-items: center;
                justify-content: center;
                color: #ffffff;
                box-shadow: 0 4px 10px rgba(79, 70, 229, 0.25);
            }

            .sidebar-nav {
                list-style: none;
                padding: 0;
                margin: 0;
                display: flex;
                flex-direction: column;
                gap: 4px;
            }

            .sidebar-nav .nav-link {
                display: flex;
                align-items: center;
                gap: 10px;
                padding: 10px 14px;
                border-radius: 10px;
                font-size: 13.5px;
                font-weight: 600;
                color: #475569;
                text-decoration: none;
                transition: all 0.15s ease;
                cursor: pointer;
                border: none;
                background: transparent;
                width: 100%;
                text-align: left;
            }

            .sidebar-nav .nav-link:hover {
                background: #f8fafc;
                color: var(--text-main);
            }

            .sidebar-nav .nav-link.active {
                background: linear-gradient(135deg, #4f46e5, #6366f1);
                color: #ffffff;
                box-shadow: 0 4px 12px rgba(79, 70, 229, 0.28);
            }

            .sidebar-section-label {
                font-size: 10.5px;
                font-weight: 700;
                text-transform: uppercase;
                letter-spacing: 0.08em;
                color: #94a3b8;
                padding: 14px 14px 6px;
            }

            .sidebar-footer {
                border-top: 1px solid var(--border-subtle);
                padding-top: 14px;
                display: flex;
                flex-direction: column;
                gap: 4px;
            }

            /* Main Area */
            .main-workspace {
                flex: 1;
                min-width: 0;
                display: flex;
                flex-direction: column;
            }

            /* Top Header Bar */
            .topbar {
                height: 64px;
                padding: 0 32px;
                display: flex;
                align-items: center;
                justify-content: space-between;
                background: rgba(255, 255, 255, 0.7);
                backdrop-filter: blur(8px);
                border-bottom: 1px solid var(--border-subtle);
                position: sticky;
                top: 0;
                z-index: 90;
            }

            .env-pill {
                display: inline-flex;
                align-items: center;
                gap: 7px;
                padding: 4px 12px;
                background: #065f46;
                color: #ecfdf5;
                border-radius: 20px;
                font-size: 10.5px;
                font-weight: 700;
                letter-spacing: 0.06em;
                text-transform: uppercase;
            }

            .env-dot {
                width: 6px;
                height: 6px;
                border-radius: 50%;
                background: #34d399;
                box-shadow: 0 0 6px #34d399;
            }

            .topbar-right {
                display: flex;
                align-items: center;
                gap: 14px;
            }

            .org-pill {
                display: inline-flex;
                align-items: center;
                gap: 8px;
                padding: 6px 14px;
                background: #ffffff;
                border: 1px solid var(--border-subtle);
                border-radius: 10px;
                font-size: 12.5px;
                font-weight: 600;
                color: #334155;
            }

            .user-chip {
                display: flex;
                align-items: center;
                gap: 10px;
                font-size: 13px;
                font-weight: 600;
                color: var(--text-main);
            }

            .user-avatar-circle {
                width: 32px;
                height: 32px;
                border-radius: 50%;
                background: linear-gradient(135deg, #4f46e5, #6366f1);
                color: #ffffff;
                display: flex;
                align-items: center;
                justify-content: center;
                font-weight: 700;
                font-size: 13px;
            }

            /* Content Container */
            .content-container {
                padding: 28px 32px 48px;
                max-width: 1320px;
                width: 100%;
                margin: 0 auto;
            }

            /* Welcome Row */
            .welcome-row {
                display: flex;
                justify-content: space-between;
                align-items: flex-end;
                margin-bottom: 24px;
                flex-wrap: wrap;
                gap: 12px;
            }

            .breadcrumb-tag {
                font-size: 11px;
                font-weight: 700;
                letter-spacing: 0.08em;
                text-transform: uppercase;
                color: var(--primary);
                margin-bottom: 4px;
            }

            .breadcrumb-tag span {
                color: #64748b;
            }

            .welcome-title {
                font-size: 28px;
                font-weight: 800;
                letter-spacing: -0.03em;
                color: var(--text-main);
                margin: 0;
            }

            .cycle-pill {
                display: inline-flex;
                align-items: center;
                gap: 8px;
                padding: 7px 14px;
                background: #ffffff;
                border: 1px solid var(--border-subtle);
                border-radius: 10px;
                font-size: 12px;
                font-weight: 600;
                color: #334155;
                font-family: 'JetBrains Mono', monospace;
            }

            /* Hero Row */
            .hero-grid {
                display: grid;
                grid-template-columns: 1.45fr 1fr;
                gap: 20px;
                margin-bottom: 20px;
            }

            .commitment-card {
                background: linear-gradient(145deg, #131b2e 0%, #0d1322 100%);
                border-radius: 18px;
                padding: 26px 28px;
                color: #ffffff;
                box-shadow: 0 14px 30px -10px rgba(15, 23, 42, 0.25);
                display: flex;
                flex-direction: column;
                justify-content: space-between;
            }

            .commitment-top {
                display: flex;
                justify-content: space-between;
                align-items: flex-start;
                margin-bottom: 20px;
            }

            .commitment-label {
                font-size: 10.5px;
                font-weight: 700;
                letter-spacing: 0.08em;
                text-transform: uppercase;
                color: #94a3b8;
                margin-bottom: 6px;
            }

            .commitment-plan {
                font-size: 26px;
                font-weight: 800;
                letter-spacing: -0.025em;
            }

            .commitment-plan span {
                font-size: 14px;
                font-weight: 500;
                color: #94a3b8;
            }

            .active-status-pill {
                display: inline-flex;
                align-items: center;
                gap: 6px;
                padding: 4px 10px;
                background: rgba(16, 185, 129, 0.14);
                border: 1px solid rgba(16, 185, 129, 0.35);
                color: #34d399;
                border-radius: 20px;
                font-size: 10.5px;
                font-weight: 700;
                letter-spacing: 0.05em;
                text-transform: uppercase;
            }

            .cycle-box {
                background: rgba(255, 255, 255, 0.05);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 12px;
                padding: 14px 16px;
            }

            .cycle-box-top {
                display: flex;
                justify-content: space-between;
                font-size: 12px;
                margin-bottom: 10px;
                color: #e2e8f0;
            }

            .cycle-elapsed {
                font-size: 11px;
                font-weight: 700;
                color: #34d399;
                font-family: 'JetBrains Mono', monospace;
            }

            .progress-track {
                height: 6px;
                background: rgba(255, 255, 255, 0.12);
                border-radius: 99px;
                overflow: hidden;
                margin-bottom: 8px;
            }

            .progress-fill {
                height: 100%;
                background: linear-gradient(90deg, #10b981, #22d3ee);
                border-radius: 99px;
                transition: width 0.4s ease;
            }

            .cycle-box-bottom {
                display: flex;
                justify-content: space-between;
                font-size: 11px;
                color: #94a3b8;
            }

            /* Lifecycle State Machine Card */
            .lifecycle-card {
                background: #ffffff;
                border: 1px solid var(--border-subtle);
                border-radius: 18px;
                padding: 24px 26px;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                box-shadow: 0 4px 16px -4px rgba(15, 23, 42, 0.04);
            }

            .lifecycle-header {
                display: flex;
                justify-content: space-between;
                align-items: flex-start;
                margin-bottom: 16px;
            }

            .lifecycle-tag {
                font-size: 10.5px;
                font-weight: 700;
                letter-spacing: 0.08em;
                text-transform: uppercase;
                color: #64748b;
                margin-bottom: 2px;
            }

            .lifecycle-title {
                font-size: 17px;
                font-weight: 700;
                color: var(--text-main);
            }

            .enforced-pill {
                display: inline-flex;
                align-items: center;
                gap: 5px;
                padding: 4px 10px;
                background: var(--primary-soft);
                color: var(--primary);
                border-radius: 20px;
                font-size: 10px;
                font-weight: 700;
                letter-spacing: 0.05em;
                text-transform: uppercase;
            }

            .state-grid {
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 8px;
                margin-bottom: 16px;
            }

            .state-node {
                padding: 12px 6px;
                border-radius: 10px;
                background: #f8fafc;
                border: 1px solid #e2e8f0;
                text-align: center;
                font-size: 11.5px;
                font-weight: 600;
                color: #64748b;
                display: flex;
                flex-direction: column;
                align-items: center;
                gap: 6px;
                transition: all 0.2s;
            }

            .state-node.active-state {
                background: linear-gradient(135deg, #4f46e5, #4338ca);
                color: #ffffff;
                border-color: #4f46e5;
                box-shadow: 0 6px 14px rgba(79, 70, 229, 0.28);
            }

            .lifecycle-note {
                font-size: 11.5px;
                color: #64748b;
                line-height: 1.5;
                margin: 0;
            }

            /* KPI Cards Row */
            .kpi-grid {
                display: grid;
                grid-template-columns: repeat(4, 1fr);
                gap: 16px;
                margin-bottom: 20px;
            }

            .kpi-card {
                background: #ffffff;
                border: 1px solid var(--border-subtle);
                border-radius: 16px;
                padding: 20px;
                box-shadow: 0 2px 10px -2px rgba(15, 23, 42, 0.03);
                transition: transform 0.15s ease, box-shadow 0.15s ease;
            }

            .kpi-card:hover {
                transform: translateY(-2px);
                box-shadow: 0 8px 20px -4px rgba(15, 23, 42, 0.06);
            }

            .kpi-top {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 12px;
            }

            .kpi-label {
                font-size: 10.5px;
                font-weight: 700;
                letter-spacing: 0.07em;
                text-transform: uppercase;
                color: #64748b;
            }

            .kpi-icon-box {
                width: 30px;
                height: 30px;
                border-radius: 8px;
                background: #f1f5f9;
                color: #475569;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 14px;
            }

            .kpi-icon-box.indigo { background: #eef2ff; color: var(--primary); }
            .kpi-icon-box.green { background: #d1fae5; color: #059669; }

            .kpi-value {
                font-size: 24px;
                font-weight: 800;
                letter-spacing: -0.025em;
                color: var(--text-main);
                margin-bottom: 4px;
            }

            .kpi-sub {
                font-size: 11.5px;
                color: #64748b;
                font-weight: 500;
            }

            /* Operations Bar */
            .ops-bar {
                background: #ffffff;
                border: 1px solid var(--border-subtle);
                border-radius: 14px;
                padding: 14px 20px;
                display: flex;
                justify-content: space-between;
                align-items: center;
                flex-wrap: wrap;
                gap: 12px;
                margin-bottom: 22px;
                box-shadow: 0 2px 8px -2px rgba(15, 23, 42, 0.03);
            }

            .ops-title {
                display: flex;
                align-items: center;
                gap: 8px;
                font-size: 13px;
                font-weight: 700;
                color: #334155;
            }

            .ops-actions {
                display: flex;
                align-items: center;
                flex-wrap: wrap;
                gap: 8px;
            }

            .btn-apex {
                background: linear-gradient(135deg, #4f46e5, #4338ca);
                color: #ffffff;
                border: none;
                border-radius: 9px;
                padding: 8px 16px;
                font-size: 13px;
                font-weight: 600;
                display: inline-flex;
                align-items: center;
                gap: 7px;
                cursor: pointer;
                box-shadow: 0 4px 12px rgba(79, 70, 229, 0.25);
                transition: all 0.15s;
            }

            .btn-apex:hover {
                background: linear-gradient(135deg, #4338ca, #3730a3);
                color: #ffffff;
                transform: translateY(-1px);
            }

            .btn-apex-outline {
                background: #ffffff;
                color: #334155;
                border: 1px solid var(--border-subtle);
                border-radius: 9px;
                padding: 8px 14px;
                font-size: 13px;
                font-weight: 600;
                display: inline-flex;
                align-items: center;
                gap: 7px;
                cursor: pointer;
                transition: all 0.15s;
            }

            .btn-apex-outline:hover {
                background: #f8fafc;
                border-color: #cbd5e1;
                color: var(--text-main);
            }

            /* Bottom Grid */
            .bottom-grid {
                display: grid;
                grid-template-columns: 1.6fr 1fr;
                gap: 20px;
            }

            .panel-card {
                background: #ffffff;
                border: 1px solid var(--border-subtle);
                border-radius: 18px;
                padding: 22px 24px;
                box-shadow: 0 2px 10px -2px rgba(15, 23, 42, 0.03);
            }

            .stream-header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 18px;
            }

            .latency-pill {
                display: inline-flex;
                align-items: center;
                gap: 6px;
                padding: 4px 10px;
                background: #f8fafc;
                border: 1px solid var(--border-subtle);
                border-radius: 8px;
                font-size: 11px;
                font-weight: 700;
                color: #475569;
                font-family: 'JetBrains Mono', monospace;
            }

            .stream-list {
                display: flex;
                flex-direction: column;
                gap: 10px;
            }

            .stream-item {
                display: flex;
                justify-content: space-between;
                align-items: center;
                padding: 12px 14px;
                background: #f8fafc;
                border: 1px solid #f1f5f9;
                border-radius: 12px;
            }

            .stream-left {
                display: flex;
                align-items: center;
                gap: 12px;
            }

            .stream-icon {
                width: 34px;
                height: 34px;
                border-radius: 9px;
                display: flex;
                align-items: center;
                justify-content: center;
                font-size: 15px;
            }

            .stream-icon.success { background: #d1fae5; color: #059669; }
            .stream-icon.indigo { background: #eef2ff; color: var(--primary); }
            .stream-icon.slate { background: #e2e8f0; color: #475569; }

            .stream-title {
                font-size: 13.5px;
                font-weight: 700;
                color: var(--text-main);
            }

            .stream-meta {
                font-size: 11.5px;
                color: #64748b;
                font-family: 'JetBrains Mono', monospace;
            }

            .stream-right {
                text-align: right;
            }

            /* SLA Card */
            .sla-top {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 16px;
            }

            .sla-badge {
                padding: 5px 10px;
                background: var(--primary-soft);
                color: var(--primary);
                border-radius: 8px;
                font-size: 10.5px;
                font-weight: 700;
                letter-spacing: 0.05em;
                text-transform: uppercase;
            }

            .uptime-text {
                font-size: 11px;
                font-weight: 700;
                color: #059669;
                font-family: 'JetBrains Mono', monospace;
                text-align: right;
            }

            .lead-box {
                display: flex;
                align-items: center;
                gap: 14px;
                padding: 16px;
                background: #f8fafc;
                border: 1px solid var(--border-subtle);
                border-radius: 14px;
                margin-bottom: 18px;
            }

            .lead-avatar {
                width: 46px;
                height: 46px;
                border-radius: 50%;
                background: linear-gradient(135deg, #1e293b, #4f46e5);
                color: #ffffff;
                display: flex;
                align-items: center;
                justify-content: center;
                font-weight: 700;
                font-size: 16px;
                flex-shrink: 0;
            }

            .badge-paid { background-color: #ecfdf5; color: #059669; border: 1px solid #a7f3d0; font-weight: 700; }
            .badge-open { background-color: #fef2f2; color: #dc2626; border: 1px solid #fecaca; font-weight: 700; }
            .badge-active { background-color: #ecfdf5; color: #059669; border: 1px solid #a7f3d0; font-weight: 700; }
            .badge-trial { background-color: #eef2ff; color: #4f46e5; border: 1px solid #c7d2fe; font-weight: 700; }
            .badge-paused { background-color: #fffbeb; color: #d97706; border: 1px solid #fde68a; font-weight: 700; }
            .badge-cancelled { background-color: #fef2f2; color: #dc2626; border: 1px solid #fecaca; font-weight: 700; }
            .badge-past_due { background-color: #fef2f2; color: #dc2626; border: 1px solid #fecaca; font-weight: 700; }

            .statement-breakdown {
                background: #f8fafc;
                border: 1px solid var(--border-subtle);
                border-radius: 12px;
                padding: 18px;
            }

            @media (max-width: 1024px) {
                .hero-grid, .bottom-grid { grid-template-columns: 1fr; }
                .kpi-grid { grid-template-columns: repeat(2, 1fr); }
            }

            @media (max-width: 768px) {
                .sidebar { display: none; }
                .topbar { padding: 0 16px; }
                .content-container { padding: 20px 16px; }
                .kpi-grid { grid-template-columns: 1fr; }
            }
        </style>
    </head>
    <body>
        <div class="app-shell">
            <!-- Left White Sidebar -->
            <aside class="sidebar">
                <div>
                    <a href="/home" class="brand-logo">
                        <div class="logo-icon">
                            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                                <path d="M3 21h18"></path>
                                <path d="M3 10h18"></path>
                                <path d="M5 6l7-3 7 3"></path>
                                <path d="M4 10v11"></path>
                                <path d="M20 10v11"></path>
                                <path d="M8 14v4"></path>
                                <path d="M12 14v4"></path>
                                <path d="M16 14v4"></path>
                            </svg>
                        </div>
                        <span>Apex Ledger</span>
                    </a>

                    <ul class="sidebar-nav nav" id="dashboardNavTabs" role="tablist">
                        <li class="nav-item w-100">
                            <a class="nav-link active" id="nav-tab-overview" data-bs-toggle="tab" href="#tab-overview">
                                <i class="bi bi-grid-1x2-fill"></i> Dashboard
                            </a>
                        </li>
                        <li class="nav-item w-100">
                            <a class="nav-link" id="nav-tab-plans" data-bs-toggle="tab" href="#tab-plans">
                                <i class="bi bi-layers"></i> Plans &amp; Proration
                            </a>
                        </li>
                        <li class="nav-item w-100">
                            <a class="nav-link" id="nav-tab-invoices" data-bs-toggle="tab" href="#tab-invoices">
                                <i class="bi bi-receipt"></i> Invoices &amp; Taxes
                            </a>
                        </li>
                        <li class="nav-item w-100">
                            <a class="nav-link" id="nav-tab-subs" data-bs-toggle="tab" href="#tab-subscriptions">
                                <i class="bi bi-repeat"></i> Subscriptions &amp; Payments
                            </a>
                        </li>

                        <li class="sidebar-section-label">Directory &amp; Security</li>
                        <li class="nav-item w-100" id="navItemCustomers">
                            <a class="nav-link" id="nav-tab-customers" data-bs-toggle="tab" href="#tab-customers">
                                <i class="bi bi-people"></i> Customers
                            </a>
                        </li>
                        <li class="nav-item w-100">
                            <a class="nav-link" id="nav-tab-audit" data-bs-toggle="tab" href="#tab-audit-history" onclick="loadAuditTab()">
                                <i class="bi bi-clock-history"></i> Audit &amp; History
                            </a>
                        </li>
                        <li class="nav-item w-100">
                            <a class="nav-link" id="nav-tab-rbac" data-bs-toggle="tab" href="#tab-rbac">
                                <i class="bi bi-shield-lock"></i> Role Matrix
                            </a>
                        </li>
                    </ul>
                </div>

                <div class="sidebar-footer">
                    <a class="nav-link" style="display:flex;align-items:center;gap:10px;padding:8px 14px;font-size:13px;font-weight:600;color:#64748b;text-decoration:none;" href="/home">
                        <i class="bi bi-house"></i> Product Home
                    </a>
                    <a class="nav-link" style="display:flex;align-items:center;gap:10px;padding:8px 14px;font-size:13px;font-weight:600;color:#64748b;text-decoration:none;" href="/docs" target="_blank">
                        <i class="bi bi-code-slash"></i> Swagger API Docs
                    </a>
                    <button class="btn btn-outline-danger btn-sm w-100 mt-2 fw-semibold" onclick="logout()">
                        <i class="bi bi-box-arrow-right me-1"></i> Sign Out
                    </button>
                </div>
            </aside>

            <!-- Main Workspace -->
            <div class="main-workspace">
                <!-- Top Bar -->
                <header class="topbar">
                    <div class="d-flex align-items-center gap-3">
                        <span class="env-pill">
                            <span class="env-dot"></span> LIVE ENVIRONMENT
                        </span>
                        <button class="btn btn-sm btn-light border d-none d-md-inline-flex align-items-center gap-1" onclick="refreshDashboardData()" style="font-size:12px;font-weight:600;">
                            <i class="bi bi-arrow-clockwise"></i> Sync
                        </button>
                    </div>

                    <div class="topbar-right">
                        <div class="org-pill">
                            <i class="bi bi-building text-primary"></i>
                            <span id="orgRoleLabel">Apex Technologies Ltd</span>
                        </div>
                        <div class="user-chip">
                            <span id="userNameLabel">Loading...</span>
                            <div class="user-avatar-circle" id="userAvatar">U</div>
                        </div>
                    </div>
                </header>

                <!-- Content Container -->
                <div class="content-container">
                    <!-- Welcome Header -->
                    <div class="welcome-row">
                        <div>
                            <div class="breadcrumb-tag">
                                INR LEDGERS <span>/</span> <span id="breadcrumbRole">WORKSPACE</span>
                            </div>
                            <h1 class="welcome-title" id="welcomeGreeting">Welcome back</h1>
                        </div>
                        <div class="cycle-pill">
                            <i class="bi bi-calendar3 text-primary"></i>
                            <span>FY 2026–27</span>
                            <span class="text-muted">&middot;</span>
                            <span id="cycleCounterBadge">Live Ledger</span>
                        </div>
                    </div>

                    <!-- Tab Content -->
                    <div class="tab-content">
                        <!-- TAB 1: DASHBOARD OVERVIEW -->
                        <div class="tab-pane fade show active" id="tab-overview">
                            <!-- Hero Row -->
                            <div class="hero-grid">
                                <!-- Dark Active Commitment Card -->
                                <div class="commitment-card">
                                    <div class="commitment-top">
                                        <div>
                                            <div class="commitment-label">ACTIVE COMMITMENT</div>
                                            <div class="commitment-plan" id="heroPlanTitle">No Active Plan <span>/month</span></div>
                                        </div>
                                        <span class="active-status-pill" id="heroSubStatusPill">
                                            <span class="env-dot"></span> IDLE
                                        </span>
                                    </div>

                                    <div class="cycle-box">
                                        <div class="cycle-box-top">
                                            <span><i class="bi bi-clock me-1"></i> <span id="heroCycleDates">Billing Cycle: Not started</span></span>
                                            <span class="cycle-elapsed" id="heroElapsedPct">0% ELAPSED</span>
                                        </div>
                                        <div class="progress-track">
                                            <div class="progress-fill" id="heroProgressBar" style="width: 0%;"></div>
                                        </div>
                                        <div class="cycle-box-bottom">
                                            <span id="heroCycleStart">-</span>
                                            <span class="text-white fw-semibold" id="heroDaysRemaining">0 days remaining</span>
                                            <span id="heroCycleEnd">-</span>
                                        </div>
                                    </div>
                                </div>

                                <!-- Strict Lifecycle Protocol State Machine Card -->
                                <div class="lifecycle-card">
                                    <div>
                                        <div class="lifecycle-header">
                                            <div>
                                                <div class="lifecycle-tag">STRICT LIFECYCLE PROTOCOL</div>
                                                <div class="lifecycle-title">State Machine</div>
                                            </div>
                                            <span class="enforced-pill">
                                                <i class="bi bi-shield-check"></i> ENFORCED STATE
                                            </span>
                                        </div>

                                        <div class="state-grid">
                                            <div class="state-node" id="stateNodeTrial">
                                                <i class="bi bi-hourglass-split"></i>
                                                <span>Trial</span>
                                            </div>
                                            <div class="state-node" id="stateNodeActive">
                                                <i class="bi bi-check-circle-fill"></i>
                                                <span>Active</span>
                                            </div>
                                            <div class="state-node" id="stateNodePastDue">
                                                <i class="bi bi-exclamation-triangle"></i>
                                                <span>Past Due</span>
                                            </div>
                                            <div class="state-node" id="stateNodeCancelled">
                                                <i class="bi bi-x-circle"></i>
                                                <span>Cancelled</span>
                                            </div>
                                        </div>
                                    </div>

                                    <p class="lifecycle-note">
                                        Automated dunning &amp; proration lock active. State transitions require cryptographic webhook confirmation.
                                    </p>
                                </div>
                            </div>

                            <!-- 4 KPI Metric Cards -->
                            <div class="kpi-grid">
                                <div class="kpi-card">
                                    <div class="kpi-top">
                                        <span class="kpi-label">NEXT BILL / OPEN DUE</span>
                                        <div class="kpi-icon-box indigo"><i class="bi bi-calendar-event"></i></div>
                                    </div>
                                    <div class="kpi-value" id="kpiNextBill">&#8377;0.00</div>
                                    <div class="kpi-sub" id="kpiNextBillSub">No open invoices</div>
                                </div>

                                <div class="kpi-card">
                                    <div class="kpi-top">
                                        <span class="kpi-label">ACTIVE SUBSCRIPTIONS</span>
                                        <div class="kpi-icon-box"><i class="bi bi-people"></i></div>
                                    </div>
                                    <div class="kpi-value" id="kpiSubs">0 <span style="font-size:15px;font-weight:600;color:#64748b;" id="kpiSubsTotal">/0</span></div>
                                    <div class="progress-track mt-2 mb-1" style="background:#e2e8f0;height:5px;">
                                        <div class="progress-fill" id="kpiSubsBar" style="width:0%;background:var(--primary);"></div>
                                    </div>
                                    <div class="kpi-sub" id="kpiSubsRatio">0 Active / 0 Trial</div>
                                </div>

                                <div class="kpi-card">
                                    <div class="kpi-top">
                                        <span class="kpi-label">PAID REVENUE</span>
                                        <div class="kpi-icon-box green"><i class="bi bi-wallet2"></i></div>
                                    </div>
                                    <div class="kpi-value" id="kpiRevenue">&#8377;0.00</div>
                                    <div class="kpi-sub" id="kpiInvoiceRatio"><span class="text-success fw-semibold">&bull; 0 Paid</span> &middot; 0 Open</div>
                                </div>

                                <div class="kpi-card">
                                    <div class="kpi-top">
                                        <span class="kpi-label">CUSTOMERS &amp; AUTO-RENEW</span>
                                        <div class="kpi-icon-box"><i class="bi bi-credit-card"></i></div>
                                    </div>
                                    <div class="kpi-value" id="kpiCustomers">0</div>
                                    <div class="kpi-sub" id="kpiAutoRenewSub">Mock Gateway &middot; Ready</div>
                                </div>
                            </div>

                            <!-- Immediate Operations Action Bar -->
                            <div class="ops-bar">
                                <div class="ops-title">
                                    <i class="bi bi-lightning-charge-fill text-primary"></i>
                                    <span>Immediate Operations</span>
                                </div>
                                <div class="ops-actions">
                                    <button class="btn-apex" data-bs-toggle="modal" data-bs-target="#createSubModal" id="btnQuickNewSub">
                                        <i class="bi bi-plus-circle"></i> New Subscription
                                    </button>
                                    <button class="btn-apex-outline" onclick="openProrationPreviewModal()">
                                        <i class="bi bi-sliders"></i> Change Plan &amp; Proration
                                    </button>
                                    <button class="btn-apex-outline" onclick="showGenerateInvoiceModal()" id="btnQuickGenInvoice">
                                        <i class="bi bi-receipt"></i> Generate Invoice
                                    </button>
                                    <button class="btn-apex-outline" onclick="switchTab('nav-tab-invoices')">
                                        <i class="bi bi-file-earmark-text"></i> Invoices
                                    </button>
                                    <button class="btn-apex-outline" data-bs-toggle="modal" data-bs-target="#createPlanModal" id="btnQuickNewPlan">
                                        <i class="bi bi-box"></i> Add Plan
                                    </button>
                                    <button class="btn-apex-outline" data-bs-toggle="modal" data-bs-target="#createCustomerModal" id="btnQuickNewCust">
                                        <i class="bi bi-person-plus"></i> Add Customer
                                    </button>
                                </div>
                            </div>

                            <!-- Bottom Row: System Stream & Enterprise SLA -->
                            <div class="bottom-grid">
                                <div class="panel-card">
                                    <div class="stream-header">
                                        <div>
                                            <div class="lifecycle-tag">SYSTEM STREAM</div>
                                            <div class="lifecycle-title">Telemetry &amp; Audit Log</div>
                                        </div>
                                        <span class="latency-pill">
                                            AVG LATENCY <i class="bi bi-graph-up text-primary"></i> 142ms
                                        </span>
                                    </div>

                                    <div class="stream-list" id="telemetryStreamList">
                                        <div class="text-center py-4 text-muted small">Loading live ledger stream...</div>
                                    </div>
                                </div>

                                <div class="panel-card d-flex flex-column justify-content-between">
                                    <div>
                                        <div class="sla-top">
                                            <span class="sla-badge"><i class="bi bi-shield-check me-1"></i> Enterprise SLA Tier 1</span>
                                            <div class="uptime-text">99.99%<br><span style="color:#64748b;font-size:9.5px;">UPTIME</span></div>
                                        </div>

                                        <div class="lead-box">
                                            <div class="lead-avatar">MV</div>
                                            <div>
                                                <div style="font-size:10px;font-weight:700;letter-spacing:0.06em;color:#64748b;text-transform:uppercase;">Dedicated Account Lead</div>
                                                <div style="font-size:15px;font-weight:700;color:var(--text-main);">Marcus Vance</div>
                                                <div style="font-size:11.5px;color:#059669;font-weight:600;">Response &lt; 15 mins (P1)</div>
                                            </div>
                                        </div>
                                    </div>

                                    <div>
                                        <div class="d-flex justify-content-between align-items-center mb-3 small">
                                            <span class="text-muted">24/7 Priority Ledger Desk</span>
                                            <span class="fw-bold text-success">Active</span>
                                        </div>
                                        <button class="btn-apex-outline w-100 justify-content-center" onclick="switchTab('nav-tab-rbac')">
                                            <i class="bi bi-shield-lock"></i> View Role &amp; SLA Matrix
                                        </button>
                                    </div>
                                </div>
                            </div>
                        </div>

                        <!-- TAB 2: INVOICES & TAXES -->
                        <div class="tab-pane fade" id="tab-invoices">
                            <div class="panel-card mb-4">
                                <div class="row g-3 align-items-center">
                                    <div class="col-md-5">
                                        <div class="input-group">
                                            <span class="input-group-text bg-white border-end-0"><i class="bi bi-search text-muted"></i></span>
                                            <input type="text" id="searchInput" class="form-control border-start-0" placeholder="Search by Invoice # (e.g. INV-202611)...">
                                        </div>
                                    </div>
                                    <div class="col-md-4">
                                        <select id="statusFilter" class="form-select">
                                            <option value="">All Statuses (Paid, Open, Void, Draft)</option>
                                            <option value="PAID">Paid</option>
                                            <option value="OPEN">Open (Unpaid)</option>
                                            <option value="DRAFT">Draft</option>
                                            <option value="VOID">Void</option>
                                        </select>
                                    </div>
                                    <div class="col-md-3 text-end">
                                        <button class="btn-apex" onclick="showGenerateInvoiceModal()">
                                            <i class="bi bi-magic"></i> Generate Invoice
                                        </button>
                                    </div>
                                </div>
                            </div>

                            <div class="panel-card p-0 overflow-hidden">
                                <div class="table-responsive">
                                    <table class="table table-hover align-middle mb-0">
                                        <thead class="table-light">
                                            <tr>
                                                <th class="ps-4">Invoice #</th>
                                                <th>Customer</th>
                                                <th>Date</th>
                                                <th>Due Date</th>
                                                <th>Total Amount</th>
                                                <th>Status</th>
                                                <th class="text-end pe-4">Actions</th>
                                            </tr>
                                        </thead>
                                        <tbody id="invoiceTableBody">
                                            <tr><td colspan="7" class="text-center py-4 text-muted">Loading invoices...</td></tr>
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>

                        <!-- TAB 3: PLANS & PRORATION -->
                        <div class="tab-pane fade" id="tab-plans">
                            <div class="d-flex justify-content-between align-items-center mb-4 flex-wrap gap-2">
                                <div>
                                    <h5 class="fw-bold mb-1">Subscription Plans &amp; Mid-Cycle Proration</h5>
                                    <p class="text-muted small m-0">Manage pricing tiers, intervals, trial periods, or preview mid-cycle plan upgrades.</p>
                                </div>
                                <div class="d-flex gap-2">
                                    <button class="btn-apex-outline" onclick="openProrationPreviewModal()">
                                        <i class="bi bi-sliders"></i> Proration Calculator
                                    </button>
                                    <button class="btn-apex" data-bs-toggle="modal" data-bs-target="#createPlanModal" id="btnTabNewPlan">
                                        <i class="bi bi-plus-circle"></i> Create Plan
                                    </button>
                                </div>
                            </div>
                            <div class="row g-4" id="plansGrid">
                                <div class="col-12 text-center py-5 text-muted">Loading plans...</div>
                            </div>
                        </div>

                        <!-- TAB 4: CUSTOMERS -->
                        <div class="tab-pane fade" id="tab-customers">
                            <div class="d-flex justify-content-between align-items-center mb-4">
                                <div>
                                    <h5 class="fw-bold mb-1">Customer Accounts</h5>
                                    <p class="text-muted small m-0">Directory of registered clients and enterprise accounts.</p>
                                </div>
                                <button class="btn-apex" data-bs-toggle="modal" data-bs-target="#createCustomerModal" id="btnTabNewCust">
                                    <i class="bi bi-person-plus"></i> Add Customer
                                </button>
                            </div>
                            <div class="panel-card p-0 overflow-hidden">
                                <div class="table-responsive">
                                    <table class="table table-hover align-middle mb-0">
                                        <thead class="table-light">
                                            <tr>
                                                <th class="ps-4">ID</th>
                                                <th>Name</th>
                                                <th>Email</th>
                                                <th>Company</th>
                                                <th>Currency</th>
                                                <th>Created Date</th>
                                                <th class="text-end pe-4">Action</th>
                                            </tr>
                                        </thead>
                                        <tbody id="customersTableBody">
                                            <tr><td colspan="7" class="text-center py-4 text-muted">Loading customers...</td></tr>
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>

                        <!-- TAB 5: PAYMENTS & SUBSCRIPTIONS -->
                        <div class="tab-pane fade" id="tab-subscriptions">
                            <div class="d-flex justify-content-between align-items-center mb-4 flex-wrap gap-2">
                                <div>
                                    <h5 class="fw-bold mb-1">Subscriptions, Payments &amp; Webhook Lifecycle</h5>
                                    <p class="text-muted small m-0">Enforced transitions: Trial &rarr; Active &rarr; Past Due &rarr; Cancelled with automated proration &amp; webhook sync.</p>
                                </div>
                                <div class="d-flex gap-2">
                                    <button class="btn-apex-outline" onclick="openProrationPreviewModal()">
                                        <i class="bi bi-arrow-left-right"></i> Change Plan / Proration
                                    </button>
                                    <button class="btn-apex" data-bs-toggle="modal" data-bs-target="#createSubModal" id="btnTabNewSub">
                                        <i class="bi bi-plus-circle"></i> Subscribe Customer
                                    </button>
                                </div>
                            </div>
                            <div class="panel-card p-0 overflow-hidden">
                                <div class="table-responsive">
                                    <table class="table table-hover align-middle mb-0">
                                        <thead class="table-light">
                                            <tr>
                                                <th class="ps-4">Sub #</th>
                                                <th>Customer</th>
                                                <th>Plan</th>
                                                <th>Status</th>
                                                <th>Renewal Date</th>
                                                <th>End-Period Cancel</th>
                                                <th class="text-end pe-4">Lifecycle Actions</th>
                                            </tr>
                                        </thead>
                                        <tbody id="subTableBody">
                                            <tr><td colspan="7" class="text-center py-4 text-muted">Loading subscriptions...</td></tr>
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>

                        <!-- TAB 6: RBAC MATRIX -->
                        <div class="tab-pane fade" id="tab-rbac">
                            <div class="panel-card">
                                <h5 class="fw-bold mb-2"><i class="bi bi-shield-lock-fill me-2 text-primary"></i>Role-Based Access Control (RBAC) Matrix</h5>
                                <p class="text-muted small mb-4">Granular security &amp; multi-tenant data isolation enforced at API dependencies and UI levels.</p>

                                <div class="table-responsive">
                                    <table class="table table-bordered align-middle">
                                        <thead class="table-light">
                                            <tr>
                                                <th>Role</th>
                                                <th>Scope Description</th>
                                                <th>Plans CRUD</th>
                                                <th>Customer Accounts</th>
                                                <th>Subscription Ops</th>
                                                <th>Billing &amp; Invoices</th>
                                                <th>PDF Downloads</th>
                                            </tr>
                                        </thead>
                                        <tbody>
                                            <tr>
                                                <td><span class="badge bg-primary px-2 py-1">ADMIN</span></td>
                                                <td>Full administrator access across all subsystems, proration engines, and user roles.</td>
                                                <td class="text-success fw-bold text-center"><i class="bi bi-check-circle-fill"></i> Full</td>
                                                <td class="text-success fw-bold text-center"><i class="bi bi-check-circle-fill"></i> Full</td>
                                                <td class="text-success fw-bold text-center"><i class="bi bi-check-circle-fill"></i> Full</td>
                                                <td class="text-success fw-bold text-center"><i class="bi bi-check-circle-fill"></i> Full</td>
                                                <td class="text-success fw-bold text-center"><i class="bi bi-check-circle-fill"></i> Yes</td>
                                            </tr>
                                            <tr>
                                                <td><span class="badge bg-info text-dark px-2 py-1">BILLING_MANAGER</span></td>
                                                <td>Operations role for finance and customer billing, proration adjustments, and invoices.</td>
                                                <td class="text-muted text-center"><i class="bi bi-eye"></i> View</td>
                                                <td class="text-success fw-bold text-center"><i class="bi bi-check-circle-fill"></i> Full</td>
                                                <td class="text-success fw-bold text-center"><i class="bi bi-check-circle-fill"></i> Full</td>
                                                <td class="text-success fw-bold text-center"><i class="bi bi-check-circle-fill"></i> Full</td>
                                                <td class="text-success fw-bold text-center"><i class="bi bi-check-circle-fill"></i> Yes</td>
                                            </tr>
                                            <tr>
                                                <td><span class="badge bg-secondary px-2 py-1">CUSTOMER</span></td>
                                                <td>Self-service client portal for reviewing own invoices, downloading receipts, and managing subscriptions.</td>
                                                <td class="text-muted text-center"><i class="bi bi-eye"></i> View</td>
                                                <td class="text-muted text-center"><i class="bi bi-person"></i> Self Only</td>
                                                <td class="text-muted text-center"><i class="bi bi-eye"></i> Self Only</td>
                                                <td class="text-muted text-center"><i class="bi bi-eye"></i> View Self</td>
                                                <td class="text-success fw-bold text-center"><i class="bi bi-check-circle-fill"></i> Yes</td>
                                            </tr>
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>

                        <!-- TAB 7: AUDIT LOG VIEWER & CUSTOMER BILLING HISTORY (M3 Task 3) -->
                        <div class="tab-pane fade" id="tab-audit-history">
                            <div class="row g-4 mb-4">
                                <!-- Left: Customer Billing Timeline -->
                                <div class="col-lg-8">
                                    <div class="panel-card h-100">
                                        <div class="d-flex justify-content-between align-items-center mb-3 flex-wrap gap-2">
                                            <div>
                                                <h5 class="fw-bold mb-0">Customer Billing Timeline</h5>
                                            </div>
                                            <select id="auditCustomerSelect" class="form-select form-select-sm" style="max-width: 260px;" onchange="loadCustomerHistoryAndSummary()">
                                                <option value="">Select customer...</option>
                                            </select>
                                        </div>
                                        <div id="customerTimelineList" class="stream-list">
                                            <div class="text-center py-4 text-muted small">Select a customer to view their chronological billing timeline.</div>
                                        </div>
                                    </div>
                                </div>

                                <!-- Right: Customer Activity Summary Card -->
                                <div class="col-lg-4">
                                    <div class="panel-card h-100">
                                        <div class="lifecycle-tag">ACTIVITY SUMMARY</div>
                                        <h5 class="fw-bold mb-3" id="summaryCustomerTitle">Customer Summary</h5>
                                        <div class="d-flex flex-column gap-2">
                                            <div class="d-flex justify-content-between align-items-center p-2 rounded-3 bg-light">
                                                <span class="small fw-semibold text-muted">Total Invoices</span>
                                                <span class="fw-bold fs-6" id="sumInvoices">0</span>
                                            </div>
                                            <div class="d-flex justify-content-between align-items-center p-2 rounded-3 bg-light">
                                                <span class="small fw-semibold text-muted">Successful Payments</span>
                                                <span class="fw-bold fs-6 text-success" id="sumPaidCount">0</span>
                                            </div>
                                            <div class="d-flex justify-content-between align-items-center p-2 rounded-3 bg-light">
                                                <span class="small fw-semibold text-muted">Total Amount Paid</span>
                                                <span class="fw-bold fs-6 text-primary" id="sumPaidAmount">&#8377;0.00</span>
                                            </div>
                                            <div class="d-flex justify-content-between align-items-center p-2 rounded-3 bg-light">
                                                <span class="small fw-semibold text-muted">Failed Payments</span>
                                                <span class="fw-bold fs-6 text-danger" id="sumFailed">0</span>
                                            </div>
                                            <div class="d-flex justify-content-between align-items-center p-2 rounded-3 bg-light">
                                                <span class="small fw-semibold text-muted">Refunds Issued</span>
                                                <span class="fw-bold fs-6" id="sumRefunds">0</span>
                                            </div>
                                        </div>
                                    </div>
                                </div>
                            </div>

                            <!-- Audit Log Viewer with Filters -->
                            <div class="panel-card">
                                <div class="d-flex justify-content-between align-items-center mb-3 flex-wrap gap-2">
                                    <div>
                                        <div class="lifecycle-tag">SYSTEM AUDIT TRAIL</div>
                                        <h5 class="fw-bold mb-0">Audit Log Viewer</h5>
                                    </div>
                                    <button class="btn-apex btn-sm" onclick="loadAuditLogs()"><i class="bi bi-funnel"></i> Apply Filters</button>
                                </div>

                                <div class="row g-2 mb-3">
                                    <div class="col-md-3">
                                        <select id="auditFilterEntity" class="form-select form-select-sm">
                                            <option value="">All Entity Types</option>
                                            <option value="subscriptions">Subscriptions</option>
                                            <option value="invoices">Invoices</option>
                                            <option value="payments">Payments</option>
                                            <option value="customers">Customers</option>
                                            <option value="plans">Plans</option>
                                        </select>
                                    </div>
                                    <div class="col-md-3">
                                        <input type="text" id="auditFilterAction" class="form-control form-control-sm" placeholder="Filter action (e.g. plan_changed)">
                                    </div>
                                    <div class="col-md-3">
                                        <input type="date" id="auditFilterStart" class="form-control form-control-sm" title="Start date">
                                    </div>
                                    <div class="col-md-3">
                                        <input type="date" id="auditFilterEnd" class="form-control form-control-sm" title="End date">
                                    </div>
                                </div>

                                <div class="table-responsive">
                                    <table class="table table-hover table-sm align-middle mb-0">
                                        <thead class="table-light">
                                            <tr>
                                                <th>Date</th>
                                                <th>Action</th>
                                                <th>Entity</th>
                                                <th>Performed By</th>
                                                <th>Details</th>
                                            </tr>
                                        </thead>
                                        <tbody id="auditLogsTableBody">
                                            <tr><td colspan="5" class="text-center py-4 text-muted">Loading audit logs...</td></tr>
                                        </tbody>
                                    </table>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>

        <!-- Subscription Plan Change History Modal (M3 Task 3) -->
        <div class="modal fade" id="subHistoryModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content rounded-4 border-0 shadow">
                    <div class="modal-header border-bottom">
                        <h6 class="modal-title fw-bold" id="subHistoryTitle">Subscription Plan Change History</h6>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body p-4" id="subHistoryBody">Loading...</div>
                    <div class="modal-footer border-top">
                        <button type="button" class="btn btn-secondary btn-sm" data-bs-dismiss="modal">Close</button>
                    </div>
                </div>
            </div>
        </div>

        <!-- Invoice Details & Mock Payment Modal -->
        <div class="modal fade" id="invoiceModal" tabindex="-1">
            <div class="modal-dialog modal-lg">
                <div class="modal-content rounded-4 border-0 shadow">
                    <div class="modal-header border-bottom">
                        <h6 class="modal-title fw-bold" id="modalInvoiceTitle">Invoice Details</h6>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body p-4" id="modalInvoiceBody">Loading...</div>
                    <div class="modal-footer border-top d-flex justify-content-between">
                        <div class="d-flex gap-2">
                            <a id="modalPdfBtn" href="#" class="btn btn-outline-danger btn-sm"><i class="bi bi-file-earmark-pdf me-1"></i> Download PDF</a>
                            <button id="modalPayBtn" class="btn-apex btn-sm" onclick="payCurrentInvoice()"><i class="bi bi-credit-card me-1"></i> Pay Now (Mock Gateway)</button>
                        </div>
                        <button type="button" class="btn btn-secondary btn-sm" data-bs-dismiss="modal">Close</button>
                    </div>
                </div>
            </div>
        </div>

        <!-- Plan Change Statement & Proration Preview Modal -->
        <div class="modal fade" id="prorationModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content rounded-4 border-0 shadow">
                    <div class="modal-header border-bottom">
                        <h6 class="modal-title fw-bold">Plan Change &amp; Proration Statement</h6>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <form id="prorationForm">
                        <div class="modal-body p-4">
                            <div id="prorationEmptyAlert" class="alert alert-warning d-none small rounded-3 mb-3">
                                <div class="fw-bold mb-1">No active subscriptions found</div>
                                <div>You need at least one active or trial subscription before changing plans.</div>
                                <button type="button" class="btn btn-sm btn-dark mt-2" onclick="switchFromProrationToCreateSub()">
                                    Create Subscription First &rarr;
                                </button>
                            </div>
                            <div class="mb-3">
                                <label class="form-label small text-muted fw-semibold">Select Subscription</label>
                                <select id="prorationSubSelect" class="form-select" onchange="updateProrationPreview()">
                                    <option value="">Choose active subscription...</option>
                                </select>
                            </div>
                            <div class="mb-4">
                                <label class="form-label small text-muted fw-semibold">Select New Plan Tier</label>
                                <select id="prorationPlanSelect" class="form-select" onchange="updateProrationPreview()">
                                    <option value="">Choose new plan tier...</option>
                                </select>
                            </div>

                            <div class="statement-breakdown" id="prorationStatementCard">
                                <div class="d-flex justify-content-between align-items-center mb-1">
                                    <strong id="previewStatementTitle">Plan change statement</strong>
                                    <span class="badge bg-primary bg-opacity-10 text-primary small" id="previewStatementDate">Mid-Cycle</span>
                                </div>
                                <div class="small text-muted mb-3" id="previewTransitionText">Pro &rarr; Premium</div>

                                <div class="d-flex justify-content-between small py-1">
                                    <span>Unused current plan credit</span>
                                    <span class="text-success fw-semibold" id="previewCredit">-&#8377;0.00</span>
                                </div>
                                <div class="d-flex justify-content-between small py-1">
                                    <span>New plan charge (remaining period)</span>
                                    <span class="fw-semibold" id="previewDebit">+&#8377;0.00</span>
                                </div>
                                <hr class="my-2">
                                <div class="d-flex justify-content-between fw-bold">
                                    <span>Amount due</span>
                                    <span id="previewDue">&#8377;0.00</span>
                                </div>
                            </div>
                        </div>
                        <div class="modal-footer border-top">
                            <button type="button" class="btn btn-secondary btn-sm" data-bs-dismiss="modal">Cancel</button>
                            <button type="submit" class="btn-apex btn-sm" id="btnConfirmUpgrade">Confirm Upgrade</button>
                        </div>
                    </form>
                </div>
            </div>
        </div>

        <!-- Generate Invoice Modal -->
        <div class="modal fade" id="genInvoiceModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content rounded-4 border-0 shadow">
                    <div class="modal-header border-bottom">
                        <h6 class="modal-title fw-bold">Generate Billing Cycle Invoice</h6>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <form id="genInvoiceForm">
                        <div class="modal-body p-4">
                            <div class="mb-3">
                                <label class="form-label small text-muted fw-semibold">Select Subscription</label>
                                <select id="genSubId" class="form-select" required>
                                    <option value="">Choose subscription...</option>
                                </select>
                                <small class="text-muted">Select an active subscription to generate line items &amp; calculate taxes.</small>
                            </div>
                        </div>
                        <div class="modal-footer border-top">
                            <button type="button" class="btn btn-secondary btn-sm" data-bs-dismiss="modal">Cancel</button>
                            <button type="submit" class="btn-apex btn-sm">Generate Invoice</button>
                        </div>
                    </form>
                </div>
            </div>
        </div>

        <!-- Create Plan Modal -->
        <div class="modal fade" id="createPlanModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content rounded-4 border-0 shadow">
                    <div class="modal-header border-bottom">
                        <h6 class="modal-title fw-bold">Create Subscription Plan</h6>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <form id="createPlanForm">
                        <div class="modal-body p-4">
                            <div class="mb-3">
                                <label class="form-label small text-muted fw-semibold">Plan Name</label>
                                <input type="text" id="planName" class="form-control" required placeholder="Premium Tier">
                            </div>
                            <div class="mb-3">
                                <label class="form-label small text-muted fw-semibold">Plan Code (Unique)</label>
                                <input type="text" id="planCode" class="form-control" required placeholder="premium-tier">
                            </div>
                            <div class="row">
                                <div class="col-6 mb-3">
                                    <label class="form-label small text-muted fw-semibold">Price (&#8377;)</label>
                                    <input type="number" step="0.01" id="planPrice" class="form-control" required placeholder="1000.00">
                                </div>
                                <div class="col-6 mb-3">
                                    <label class="form-label small text-muted fw-semibold">Billing Interval</label>
                                    <select id="planInterval" class="form-select">
                                        <option value="monthly">Monthly</option>
                                        <option value="annual">Annual</option>
                                    </select>
                                </div>
                            </div>
                            <div class="mb-3">
                                <label class="form-label small text-muted fw-semibold">Trial Period Days</label>
                                <input type="number" id="planTrial" class="form-control" value="14">
                            </div>
                            <div class="mb-3">
                                <label class="form-label small text-muted fw-semibold">Description</label>
                                <textarea id="planDesc" class="form-control" rows="2" placeholder="Plan highlights..."></textarea>
                            </div>
                        </div>
                        <div class="modal-footer border-top">
                            <button type="button" class="btn btn-secondary btn-sm" data-bs-dismiss="modal">Cancel</button>
                            <button type="submit" class="btn-apex btn-sm">Create Plan</button>
                        </div>
                    </form>
                </div>
            </div>
        </div>

        <!-- Create Customer Modal -->
        <div class="modal fade" id="createCustomerModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content rounded-4 border-0 shadow">
                    <div class="modal-header border-bottom">
                        <h6 class="modal-title fw-bold">Add Customer Profile</h6>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <form id="createCustomerForm">
                        <div class="modal-body p-4">
                            <div class="mb-3">
                                <label class="form-label small text-muted fw-semibold">Full Name</label>
                                <input type="text" id="custName" class="form-control" required placeholder="Sarah Connor">
                            </div>
                            <div class="mb-3">
                                <label class="form-label small text-muted fw-semibold">Email Address</label>
                                <input type="email" id="custEmail" class="form-control" required placeholder="sarah@apextech.com">
                            </div>
                            <div class="mb-3">
                                <label class="form-label small text-muted fw-semibold">Company Name</label>
                                <input type="text" id="custCompany" class="form-control" placeholder="Apex Technologies Ltd">
                            </div>
                            <div class="mb-3">
                                <label class="form-label small text-muted fw-semibold">Currency</label>
                                <select id="custCurrency" class="form-select">
                                    <option value="INR">INR (&#8377;)</option>
                                    <option value="USD">USD ($)</option>
                                    <option value="EUR">EUR (&euro;)</option>
                                    <option value="GBP">GBP (&pound;)</option>
                                </select>
                            </div>
                        </div>
                        <div class="modal-footer border-top">
                            <button type="button" class="btn btn-secondary btn-sm" data-bs-dismiss="modal">Cancel</button>
                            <button type="submit" class="btn-apex btn-sm">Save Customer</button>
                        </div>
                    </form>
                </div>
            </div>
        </div>

        <!-- Create Subscription Modal -->
        <div class="modal fade" id="createSubModal" tabindex="-1">
            <div class="modal-dialog">
                <div class="modal-content rounded-4 border-0 shadow">
                    <div class="modal-header border-bottom">
                        <h6 class="modal-title fw-bold">Create Subscription</h6>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <form id="createSubForm">
                        <div class="modal-body p-4">
                            <div id="createSubEmptyCustAlert" class="alert alert-info d-none small rounded-3 mb-3">
                                No customer profile found yet. Add a customer first to subscribe them to a plan.
                            </div>
                            <div class="mb-3">
                                <label class="form-label small text-muted fw-semibold">Select Customer</label>
                                <select id="subCustId" class="form-select" required>
                                    <option value="">Choose customer...</option>
                                </select>
                            </div>
                            <div class="mb-3">
                                <label class="form-label small text-muted fw-semibold">Select Subscription Plan</label>
                                <select id="subPlanId" class="form-select" required>
                                    <option value="">Choose plan...</option>
                                </select>
                            </div>
                            <div class="form-check form-switch mb-3">
                                <input class="form-check-input" type="checkbox" id="subWithTrial" checked>
                                <label class="form-check-label small" for="subWithTrial">Start with Trial Period</label>
                            </div>
                        </div>
                        <div class="modal-footer border-top">
                            <button type="button" class="btn btn-secondary btn-sm" data-bs-dismiss="modal">Cancel</button>
                            <button type="submit" class="btn-apex btn-sm">Subscribe</button>
                        </div>
                    </form>
                </div>
            </div>
        </div>

        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
        <script>
            let currentUser = null;
            let currentToken = null;
            let currentViewingInvoiceId = null;
            let currentViewingInvoice = null;
            let invoiceModalInstance;
            let genInvoiceModalInstance;
            let prorationModalInstance;
            let allPlansCache = [];
            let allSubsCache = [];
            let allInvoicesCache = [];
            let allCustomersCache = [];

            document.addEventListener('DOMContentLoaded', () => {
                invoiceModalInstance = new bootstrap.Modal(document.getElementById('invoiceModal'));
                genInvoiceModalInstance = new bootstrap.Modal(document.getElementById('genInvoiceModal'));
                prorationModalInstance = new bootstrap.Modal(document.getElementById('prorationModal'));

                // Cross-origin session handoff support
                const urlParams = new URLSearchParams(window.location.search);
                const queryToken = urlParams.get('token');
                const queryUser = urlParams.get('user');
                if (queryToken) {
                    localStorage.setItem('access_token', queryToken);
                    if (queryUser) localStorage.setItem('user', decodeURIComponent(queryUser));
                    window.history.replaceState({}, document.title, window.location.pathname);
                }

                currentToken = localStorage.getItem('access_token');
                const userJson = localStorage.getItem('user');

                if (!currentToken) {
                    window.location.href = '/signin';
                    return;
                }

                if (userJson) {
                    try {
                        currentUser = JSON.parse(userJson);
                    } catch(e) {
                        currentUser = null;
                    }
                }

                initUserUI();
                refreshDashboardData();

                document.getElementById('searchInput').addEventListener('input', debounce(loadInvoices, 300));
                document.getElementById('statusFilter').addEventListener('change', loadInvoices);
            });

            function switchTab(navLinkId) {
                const el = document.getElementById(navLinkId);
                if (el) {
                    const tab = new bootstrap.Tab(el);
                    tab.show();
                }
            }

            function initUserUI() {
                if (!currentUser) return;
                const fullName = currentUser.full_name || currentUser.email || 'User';
                const firstName = fullName.split(' ')[0];
                const role = (currentUser.role || 'customer').toUpperCase();

                document.getElementById('userNameLabel').textContent = firstName;
                document.getElementById('welcomeGreeting').textContent = `Welcome back, ${firstName}`;
                document.getElementById('userAvatar').textContent = firstName.charAt(0).toUpperCase();
                document.getElementById('orgRoleLabel').textContent = currentUser.email || 'Apex Workspace';
                document.getElementById('breadcrumbRole').textContent = `${role} PORTAL`;

                if (role === 'CUSTOMER') {
                    if (document.getElementById('btnQuickNewPlan')) document.getElementById('btnQuickNewPlan').style.display = 'none';
                    if (document.getElementById('btnTabNewPlan')) document.getElementById('btnTabNewPlan').style.display = 'none';
                }
            }

            function debounce(func, wait) {
                let timeout;
                return function(...args) {
                    clearTimeout(timeout);
                    timeout = setTimeout(() => func.apply(this, args), wait);
                };
            }

            async function refreshDashboardData() {
                await Promise.all([
                    loadPlans(),
                    loadCustomers(),
                    loadSubscriptions(),
                    loadInvoices()
                ]);
                updateHeroAndTelemetry();
            }

            function logout() {
                localStorage.removeItem('access_token');
                localStorage.removeItem('user');
                window.location.href = '/signin';
            }

            function showGenerateInvoiceModal() {
                const sel = document.getElementById('genSubId');
                const activeSubs = allSubsCache.filter(s => s.status !== 'cancelled');
                if (activeSubs.length === 0) {
                    sel.innerHTML = '<option value="">No active subscriptions available</option>';
                } else {
                    sel.innerHTML = activeSubs.map(s => {
                        const cust = allCustomersCache.find(c => c.id === s.customer_id);
                        const plan = allPlansCache.find(p => p.id === s.plan_id);
                        return `<option value="${s.id}">Sub #${s.id} - ${cust ? cust.name : 'Customer #' + s.customer_id} (${plan ? plan.name : 'Plan #' + s.plan_id})</option>`;
                    }).join('');
                }
                genInvoiceModalInstance.show();
            }

            function updateHeroAndTelemetry() {
                // Reset State Machine nodes
                ['stateNodeTrial', 'stateNodeActive', 'stateNodePastDue', 'stateNodeCancelled'].forEach(id => {
                    document.getElementById(id).classList.remove('active-state');
                });

                const primarySub = allSubsCache.find(s => s.status === 'active') || allSubsCache[0];
                const planTitleEl = document.getElementById('heroPlanTitle');
                const statusPillEl = document.getElementById('heroSubStatusPill');
                const cycleDatesEl = document.getElementById('heroCycleDates');
                const elapsedPctEl = document.getElementById('heroElapsedPct');
                const progressBarEl = document.getElementById('heroProgressBar');
                const cycleStartEl = document.getElementById('heroCycleStart');
                const cycleEndEl = document.getElementById('heroCycleEnd');
                const daysRemEl = document.getElementById('heroDaysRemaining');

                if (primarySub) {
                    const matchedPlan = allPlansCache.find(p => p.id === primarySub.plan_id);
                    const planName = matchedPlan ? matchedPlan.name : `Plan #${primarySub.plan_id}`;
                    const planPrice = matchedPlan ? parseFloat(matchedPlan.price).toFixed(0) : '0';
                    const interval = matchedPlan && matchedPlan.billing_interval === 'annual' ? '/year' : '/month';

                    planTitleEl.innerHTML = `${planName} &#8377;${planPrice} <span>${interval}</span>`;
                    const st = (primarySub.status || 'active').toLowerCase();
                    statusPillEl.innerHTML = `<span class="env-dot"></span> ${st.toUpperCase()}`;

                    if (st === 'trial') document.getElementById('stateNodeTrial').classList.add('active-state');
                    else if (st === 'active') document.getElementById('stateNodeActive').classList.add('active-state');
                    else if (st === 'past_due') document.getElementById('stateNodePastDue').classList.add('active-state');
                    else if (st === 'cancelled') document.getElementById('stateNodeCancelled').classList.add('active-state');

                    const startStr = primarySub.current_period_start ? primarySub.current_period_start.substring(0, 10) : (primarySub.start_date ? primarySub.start_date.substring(0, 10) : '-');
                    const endStr = primarySub.current_period_end ? primarySub.current_period_end.substring(0, 10) : '-';
                    cycleDatesEl.textContent = `Billing Cycle: ${startStr} - ${endStr}`;
                    cycleStartEl.textContent = startStr;
                    cycleEndEl.textContent = endStr;

                    if (primarySub.current_period_start && primarySub.current_period_end) {
                        const startMs = new Date(primarySub.current_period_start).getTime();
                        const endMs = new Date(primarySub.current_period_end).getTime();
                        const nowMs = Date.now();
                        const totalMs = Math.max(endMs - startMs, 1);
                        const elapsedPct = Math.min(100, Math.max(0, Math.round(((nowMs - startMs) / totalMs) * 100)));
                        const daysLeft = Math.max(0, Math.ceil((endMs - nowMs) / (1000 * 60 * 60 * 24)));
                        elapsedPctEl.textContent = `${elapsedPct}% ELAPSED`;
                        progressBarEl.style.width = `${elapsedPct}%`;
                        daysRemEl.textContent = `${daysLeft} days remaining`;
                    }
                } else {
                    planTitleEl.innerHTML = `No Active Plan <span>/month</span>`;
                    statusPillEl.innerHTML = `<span class="env-dot" style="background:#94a3b8;box-shadow:none;"></span> NO SUB`;
                    cycleDatesEl.textContent = 'Billing Cycle: No active subscription';
                    elapsedPctEl.textContent = '0% ELAPSED';
                    progressBarEl.style.width = '0%';
                    cycleStartEl.textContent = '-';
                    cycleEndEl.textContent = '-';
                    daysRemEl.textContent = 'Create a subscription to start';
                }

                // Telemetry & Audit Log Stream (purely derived from user's isolated real data)
                const streamEl = document.getElementById('telemetryStreamList');
                const items = [];

                allInvoicesCache.slice(0, 3).forEach(inv => {
                    const isPaid = (inv.status || '').toLowerCase() === 'paid';
                    items.push(`
                        <div class="stream-item">
                            <div class="stream-left">
                                <div class="stream-icon ${isPaid ? 'success' : 'indigo'}">
                                    <i class="bi ${isPaid ? 'bi-check-circle-fill' : 'bi-receipt'}"></i>
                                </div>
                                <div>
                                    <div class="stream-title">${isPaid ? 'Invoice settled' : 'Invoice generated'}</div>
                                    <div class="stream-meta">${inv.invoice_number} &middot; Automated INR Ledger</div>
                                </div>
                            </div>
                            <div class="stream-right">
                                <div class="fw-bold" style="font-size:13.5px;">&#8377;${parseFloat(inv.total_amount || 0).toFixed(2)}</div>
                                <div class="stream-meta ${isPaid ? 'text-success' : 'text-danger'} fw-bold">${(inv.status || 'open').toUpperCase()}</div>
                            </div>
                        </div>
                    `);
                });

                if (primarySub) {
                    items.push(`
                        <div class="stream-item">
                            <div class="stream-left">
                                <div class="stream-icon slate"><i class="bi bi-calendar-check"></i></div>
                                <div>
                                    <div class="stream-title">Subscription #${primarySub.id} lifecycle active</div>
                                    <div class="stream-meta">Strict Lifecycle Protocol &middot; State: ${(primarySub.status || '').toUpperCase()}</div>
                                </div>
                            </div>
                            <div class="stream-right">
                                <div class="fw-bold text-primary" style="font-size:12px;">ENFORCED</div>
                                <div class="stream-meta">Auto-Sync</div>
                            </div>
                        </div>
                    `);
                }

                if (items.length === 0) {
                    streamEl.innerHTML = '<div class="text-center py-4 text-muted small">No billing events recorded yet. Create a customer &amp; subscription to view live ledger telemetry.</div>';
                } else {
                    streamEl.innerHTML = items.join('');
                }
            }

            document.getElementById('genInvoiceForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const subId = parseInt(document.getElementById('genSubId').value);
                if (!subId) return alert('Please select a subscription');
                try {
                    const res = await fetch('/api/v1/invoices/generate', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'Authorization': `Bearer ${currentToken}`
                        },
                        body: JSON.stringify({ subscription_id: subId })
                    });
                    const data = await res.json();
                    if (res.ok) {
                        genInvoiceModalInstance.hide();
                        alert(`Invoice ${data.invoice_number} successfully created!`);
                        refreshDashboardData();
                    } else {
                        const errMsg = typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail);
                        alert(errMsg || 'Failed to generate invoice');
                    }
                } catch(err) {
                    alert('Error communicating with billing engine');
                }
            });

            // ------------------ INVOICES ------------------
            async function loadInvoices() {
                const search = document.getElementById('searchInput').value.trim();
                const status = document.getElementById('statusFilter').value;
                let url = '/api/v1/invoices?';
                if (search) url += `search=${encodeURIComponent(search)}&`;
                if (status) url += `status_filter=${encodeURIComponent(status)}&`;

                try {
                    const res = await fetch(url, { headers: { 'Authorization': `Bearer ${currentToken}` } });
                    const list = await res.json();
                    allInvoicesCache = Array.isArray(list) ? list : [];
                    renderInvoicesTable(allInvoicesCache);
                    updateInvoiceMetrics(allInvoicesCache);
                } catch (e) {
                    document.getElementById('invoiceTableBody').innerHTML = '<tr><td colspan="7" class="text-center text-danger py-4">Failed to load invoices</td></tr>';
                }
            }

            function updateInvoiceMetrics(list) {
                if (!list || !Array.isArray(list)) return;
                const paid = list.filter(i => (i.status || '').toLowerCase() === 'paid');
                const open = list.filter(i => (i.status || '').toLowerCase() === 'open');
                const totalPaidRevenue = paid.reduce((acc, i) => acc + parseFloat(i.total_amount || 0), 0);
                const totalOpenDue = open.reduce((acc, i) => acc + parseFloat(i.total_amount || 0), 0);

                document.getElementById('kpiRevenue').textContent = `₹${totalPaidRevenue.toFixed(2)}`;
                document.getElementById('kpiInvoiceRatio').innerHTML = `<span class="text-success fw-semibold">&bull; ${paid.length} Paid</span> &middot; ${open.length} Open`;

                document.getElementById('kpiNextBill').textContent = `₹${totalOpenDue.toFixed(2)}`;
                document.getElementById('kpiNextBillSub').textContent = open.length > 0 && open[0].due_date
                    ? `Due ${open[0].due_date.substring(0, 10)}`
                    : 'All invoices settled';
            }

            function renderInvoicesTable(invoices) {
                const tbody = document.getElementById('invoiceTableBody');
                if (!invoices || invoices.length === 0) {
                    tbody.innerHTML = '<tr><td colspan="7" class="text-center py-4 text-muted">No invoices found.</td></tr>';
                    return;
                }

                tbody.innerHTML = invoices.map(inv => `
                    <tr>
                        <td class="fw-bold ps-4">${inv.invoice_number}</td>
                        <td>Customer #${inv.customer_id}</td>
                        <td>${inv.created_at ? inv.created_at.substring(0, 10) : '-'}</td>
                        <td>${inv.due_date ? inv.due_date.substring(0, 10) : '-'}</td>
                        <td class="fw-semibold">&#8377;${parseFloat(inv.total_amount).toFixed(2)}</td>
                        <td>
                            <span class="badge ${inv.status.toLowerCase() === 'paid' ? 'badge-paid' : 'badge-open'} px-2 py-1">
                                ${inv.status.toUpperCase()}
                            </span>
                        </td>
                        <td class="text-end pe-4">
                            <button class="btn btn-sm btn-outline-secondary me-1" onclick="viewInvoice(${inv.id})"><i class="bi bi-eye"></i> Details</button>
                            <a class="btn btn-sm btn-outline-danger" href="/api/v1/payments/invoices/${inv.id}/pdf"><i class="bi bi-download"></i> PDF</a>
                        </td>
                    </tr>
                `).join('');
            }

            async function viewInvoice(id) {
                currentViewingInvoiceId = id;
                const res = await fetch(`/api/v1/payments/invoices/${id}/detailed`, {
                    headers: { 'Authorization': `Bearer ${currentToken}` }
                });
                if (!res.ok) return alert('Failed to fetch invoice details');
                const inv = await res.json();
                currentViewingInvoice = inv;

                document.getElementById('modalInvoiceTitle').textContent = `Invoice ${inv.invoice_number}`;
                document.getElementById('modalPdfBtn').href = `/api/v1/payments/invoices/${inv.id}/pdf`;

                const payBtn = document.getElementById('modalPayBtn');
                payBtn.style.display = inv.status.toLowerCase() === 'paid' ? 'none' : 'inline-flex';

                let lineItemsHtml = (inv.line_items || []).map(li => `
                    <tr>
                        <td>${li.description}</td>
                        <td><span class="badge bg-light text-dark border">${li.item_type}</span></td>
                        <td>${li.quantity}</td>
                        <td>&#8377;${parseFloat(li.unit_price).toFixed(2)}</td>
                        <td class="text-end fw-semibold">&#8377;${parseFloat(li.amount).toFixed(2)}</td>
                    </tr>
                `).join('');

                document.getElementById('modalInvoiceBody').innerHTML = `
                    <div class="row mb-3">
                        <div class="col-6">
                            <p class="mb-1 text-muted small">Customer ID: <strong>#${inv.customer_id}</strong></p>
                            <p class="mb-1 text-muted small">Created: <strong>${inv.created_at ? inv.created_at.substring(0, 10) : '-'}</strong></p>
                        </div>
                        <div class="col-6 text-end">
                            <p class="mb-1 text-muted small">Status: <span class="badge ${inv.status === 'paid' ? 'badge-paid' : 'badge-open'}">${inv.status.toUpperCase()}</span></p>
                            <p class="mb-1 text-muted small">Due Date: <strong>${inv.due_date ? inv.due_date.substring(0, 10) : '-'}</strong></p>
                        </div>
                    </div>
                    <table class="table table-sm table-bordered mt-2">
                        <thead class="table-light">
                            <tr><th>Description</th><th>Type</th><th>Qty</th><th>Unit</th><th class="text-end">Amount</th></tr>
                        </thead>
                        <tbody>${lineItemsHtml}</tbody>
                        <tfoot>
                            <tr><td colspan="4" class="text-end">Subtotal:</td><td class="text-end fw-semibold">&#8377;${parseFloat(inv.subtotal).toFixed(2)}</td></tr>
                            <tr><td colspan="4" class="text-end">Tax (${((inv.tax_rate || 0.1)*100).toFixed(1)}%):</td><td class="text-end">&#8377;${parseFloat(inv.tax).toFixed(2)}</td></tr>
                            <tr class="table-active"><td colspan="4" class="text-end fw-bold">Total:</td><td class="text-end fw-bold">&#8377;${parseFloat(inv.total_amount).toFixed(2)}</td></tr>
                        </tfoot>
                    </table>
                `;
                invoiceModalInstance.show();
            }

            async function payCurrentInvoice() {
                if (!currentViewingInvoiceId || !currentViewingInvoice) return;
                const payBtn = document.getElementById('modalPayBtn');
                payBtn.disabled = true;
                payBtn.textContent = 'Processing Payment...';

                try {
                    const res = await fetch('/api/v1/payments/process-mock', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'Authorization': `Bearer ${currentToken}`
                        },
                        body: JSON.stringify({
                            invoice_id: currentViewingInvoice.id,
                            customer_id: currentViewingInvoice.customer_id,
                            amount: parseFloat(currentViewingInvoice.total_amount),
                            currency: currentViewingInvoice.currency || 'INR',
                            force_status: 'succeeded'
                        })
                    });
                    const data = await res.json();
                    if (res.ok) {
                        alert(`Payment Successful!\nTransaction ID: ${data.transaction_reference || data.payment_reference}\nStatus: ${data.status.toUpperCase()}`);
                        invoiceModalInstance.hide();
                        refreshDashboardData();
                    } else {
                        const errMsg = typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail);
                        alert(errMsg || 'Payment simulation failed');
                    }
                } catch(e) {
                    alert('Error communicating with mock payment gateway');
                } finally {
                    payBtn.disabled = false;
                    payBtn.innerHTML = '<i class="bi bi-credit-card me-1"></i> Pay Now (Mock Gateway)';
                }
            }

            // ------------------ PRORATION PREVIEW ------------------
            function switchFromProrationToCreateSub() {
                prorationModalInstance.hide();
                const createSubEl = document.getElementById('createSubModal');
                populateCreateSubModalDropdowns();
                bootstrap.Modal.getOrCreateInstance(createSubEl).show();
            }

            function openCreateSubWithSelection(preCustId = null, prePlanId = null) {
                populateCreateSubModalDropdowns();
                if (preCustId) document.getElementById('subCustId').value = preCustId;
                if (prePlanId) document.getElementById('subPlanId').value = prePlanId;
                bootstrap.Modal.getOrCreateInstance(document.getElementById('createSubModal')).show();
            }

            function populateCreateSubModalDropdowns() {
                const custSel = document.getElementById('subCustId');
                const planSel = document.getElementById('subPlanId');
                const emptyAlert = document.getElementById('createSubEmptyCustAlert');

                if (allCustomersCache.length === 0) {
                    emptyAlert.classList.remove('d-none');
                    custSel.innerHTML = '<option value="">No customers available (Add Customer first)</option>';
                } else {
                    emptyAlert.classList.add('d-none');
                    custSel.innerHTML = allCustomersCache.map(c =>
                        `<option value="${c.id}">${c.name} (${c.email})</option>`
                    ).join('');
                }

                const activePlans = allPlansCache.filter(p => !p.is_archived);
                if (activePlans.length === 0) {
                    planSel.innerHTML = '<option value="">No plans available (Add Plan first)</option>';
                } else {
                    planSel.innerHTML = activePlans.map(p =>
                        `<option value="${p.id}">${p.name} - ₹${parseFloat(p.price).toFixed(2)}/${p.billing_interval}</option>`
                    ).join('');
                }
            }

            document.getElementById('createSubModal').addEventListener('show.bs.modal', populateCreateSubModalDropdowns);

            function openProrationPreviewModal() {
                const subSelect = document.getElementById('prorationSubSelect');
                const planSelect = document.getElementById('prorationPlanSelect');
                const emptyAlert = document.getElementById('prorationEmptyAlert');
                const confirmBtn = document.getElementById('btnConfirmUpgrade');

                const eligibleSubs = allSubsCache.filter(s => s.status !== 'cancelled');
                if (eligibleSubs.length === 0) {
                    emptyAlert.classList.remove('d-none');
                    subSelect.innerHTML = '<option value="">No active subscriptions found...</option>';
                    subSelect.disabled = true;
                    confirmBtn.disabled = true;
                } else {
                    emptyAlert.classList.add('d-none');
                    subSelect.disabled = false;
                    confirmBtn.disabled = false;
                    subSelect.innerHTML = eligibleSubs.map(s => {
                        const cust = allCustomersCache.find(c => c.id === s.customer_id);
                        const plan = allPlansCache.find(p => p.id === s.plan_id);
                        return `<option value="${s.id}">Sub #${s.id} - ${cust ? cust.name : 'Customer #' + s.customer_id} (${plan ? plan.name : 'Plan #' + s.plan_id})</option>`;
                    }).join('');
                }

                planSelect.innerHTML = '<option value="">Choose new plan tier...</option>' +
                    allPlansCache.filter(p => !p.is_archived).map(p => `
                        <option value="${p.id}" data-price="${p.price}" data-name="${p.name}">${p.name} - ₹${parseFloat(p.price).toFixed(2)}/${p.billing_interval}</option>
                    `).join('');

                updateProrationPreview();
                prorationModalInstance.show();
            }

            function updateProrationPreview() {
                const subId = document.getElementById('prorationSubSelect').value;
                const planSelect = document.getElementById('prorationPlanSelect');
                const newPlanId = planSelect.value;

                if (!subId || !newPlanId) return;

                const sub = allSubsCache.find(s => s.id == subId);
                const currentPlan = allPlansCache.find(p => p.id == (sub ? sub.plan_id : null));
                const opt = planSelect.selectedOptions[0];
                const newPlanName = opt ? opt.getAttribute('data-name') : 'New Plan';
                const newPlanPrice = opt ? parseFloat(opt.getAttribute('data-price')) : 0;
                const currentPlanPrice = currentPlan ? parseFloat(currentPlan.price) : 0;

                const unusedCredit = currentPlanPrice * 0.5;
                const newDebit = newPlanPrice * 0.5;
                const netDue = Math.max(0, newDebit - unusedCredit);

                document.getElementById('previewTransitionText').textContent = `${currentPlan ? currentPlan.name : 'Current'} → ${newPlanName} (15 days remaining)`;
                document.getElementById('previewCredit').textContent = `-₹${unusedCredit.toFixed(2)}`;
                document.getElementById('previewDebit').textContent = `+₹${newDebit.toFixed(2)}`;
                document.getElementById('previewDue').textContent = `₹${netDue.toFixed(2)}`;
            }

            document.getElementById('prorationForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const subId = document.getElementById('prorationSubSelect').value;
                const newPlanId = parseInt(document.getElementById('prorationPlanSelect').value);
                if (!subId || !newPlanId) return alert('Select subscription and new plan');

                const btn = document.getElementById('btnConfirmUpgrade');
                btn.disabled = true;
                btn.textContent = 'Applying Proration...';

                try {
                    const res = await fetch(`/api/v1/subscriptions/${subId}/change-plan`, {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json', 'Authorization': `Bearer ${currentToken}`},
                        body: JSON.stringify({ new_plan_id: newPlanId })
                    });
                    const data = await res.json();
                    if (res.ok) {
                        alert(`Plan upgrade applied successfully!\nProration Adjustment Invoice created.`);
                        prorationModalInstance.hide();
                        refreshDashboardData();
                    } else {
                        alert(data.detail || 'Plan change failed');
                    }
                } catch(err) {
                    alert('Error changing plan');
                } finally {
                    btn.disabled = false;
                    btn.textContent = 'Confirm Upgrade';
                }
            });

            // ------------------ PLANS ------------------
            async function loadPlans() {
                try {
                    const res = await fetch('/api/v1/plans?include_archived=true');
                    allPlansCache = await res.json();
                    const grid = document.getElementById('plansGrid');
                    if (!allPlansCache || allPlansCache.length === 0) {
                        grid.innerHTML = '<div class="col-12 text-center py-5 text-muted">No pricing plans created yet.</div>';
                        return;
                    }
                    grid.innerHTML = allPlansCache.map(p => `
                        <div class="col-md-4">
                            <div class="panel-card h-100 d-flex flex-column ${p.is_archived ? 'opacity-75' : ''}">
                                <div class="d-flex justify-content-between align-items-center mb-2">
                                    <h5 class="fw-bold mb-0">${p.name}</h5>
                                    <span class="badge ${p.is_archived ? 'bg-secondary' : 'bg-primary bg-opacity-10 text-primary'}">${p.is_archived ? 'Archived' : p.billing_interval}</span>
                                </div>
                                <p class="text-muted small">${p.description || 'Full-featured tier.'}</p>
                                <h3 class="fw-bold my-3 text-primary">&#8377;${parseFloat(p.price).toFixed(2)} <span class="text-muted fs-6 fw-normal">/${p.billing_interval === 'monthly' ? 'mo' : 'yr'}</span></h3>
                                <ul class="list-unstyled text-muted small mb-4">
                                    <li><i class="bi bi-check2 text-success me-2"></i> ${p.trial_period_days} Days Free Trial</li>
                                    <li><i class="bi bi-check2 text-success me-2"></i> Code: <code>${p.code}</code></li>
                                </ul>
                                <div class="mt-auto d-flex flex-column gap-2">
                                    ${p.is_archived ? '' : `<button class="btn-apex btn-sm w-100 justify-content-center" onclick="openCreateSubWithSelection(null, ${p.id})"><i class="bi bi-plus-circle"></i> Subscribe Customer</button>`}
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
                    headers: {'Content-Type': 'application/json', 'Authorization': `Bearer ${currentToken}`},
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
                    refreshDashboardData();
                } else {
                    const data = await res.json();
                    alert(data.detail || 'Plan creation failed');
                }
            });

            async function archivePlan(id) {
                if (!confirm('Are you sure you want to archive this plan?')) return;
                await fetch(`/api/v1/plans/${id}/archive`, {method: 'POST', headers: {'Authorization': `Bearer ${currentToken}`}});
                refreshDashboardData();
            }

            // ------------------ CUSTOMERS ------------------
            async function loadCustomers() {
                try {
                    const res = await fetch('/api/v1/customers', { headers: { 'Authorization': 'Bearer ' + currentToken } });
                    const customers = await res.json();
                    allCustomersCache = Array.isArray(customers) ? customers : [];
                    document.getElementById('kpiCustomers').textContent = allCustomersCache.length;
                    const tbody = document.getElementById('customersTableBody');
                    if (!customers || customers.length === 0) {
                        tbody.innerHTML = '<tr><td colspan="7" class="text-center py-4 text-muted">No customers registered yet.</td></tr>';
                        return;
                    }
                    tbody.innerHTML = customers.map(c => `
                        <tr>
                            <td class="fw-bold ps-4">#${c.id}</td>
                            <td class="fw-semibold text-dark">${c.name}</td>
                            <td>${c.email}</td>
                            <td>${c.company || '-'}</td>
                            <td><span class="badge bg-light text-dark border">${c.currency}</span></td>
                            <td>${c.created_at ? c.created_at.substring(0, 10) : '-'}</td>
                            <td class="text-end pe-4">
                                <button class="btn-apex-outline btn-sm me-1" onclick="openCustomerHistoryTab(${c.id})"><i class="bi bi-clock-history"></i> History</button>
                                <button class="btn-apex btn-sm" onclick="openCreateSubWithSelection(${c.id}, null)"><i class="bi bi-plus-circle"></i> Subscribe</button>
                            </td>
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
                    headers: {'Content-Type': 'application/json', 'Authorization': `Bearer ${currentToken}`},
                    body: JSON.stringify({
                        name: document.getElementById('custName').value,
                        email: document.getElementById('custEmail').value,
                        company: document.getElementById('custCompany').value,
                        currency: document.getElementById('custCurrency').value,
                    })
                });
                if (res.ok) {
                    bootstrap.Modal.getInstance(document.getElementById('createCustomerModal')).hide();
                    refreshDashboardData();
                } else {
                    const data = await res.json();
                    alert(data.detail || 'Customer creation failed');
                }
            });

            // ------------------ SUBSCRIPTIONS ------------------
            async function loadSubscriptions() {
                try {
                    const res = await fetch('/api/v1/subscriptions', { headers: { 'Authorization': 'Bearer ' + currentToken } });
                    const subs = await res.json();
                    allSubsCache = Array.isArray(subs) ? subs : [];
                    const total = allSubsCache.length;
                    const activeCount = allSubsCache.filter(s => s.status === 'active').length;
                    const trialCount = allSubsCache.filter(s => s.status === 'trial').length;

                    document.getElementById('kpiSubs').innerHTML = `${activeCount} <span style="font-size:15px;font-weight:600;color:#64748b;">/${total}</span>`;
                    document.getElementById('kpiSubsRatio').textContent = `${activeCount} Active / ${trialCount} Trial`;
                    document.getElementById('kpiSubsBar').style.width = total > 0 ? `${Math.round((activeCount / total) * 100)}%` : '0%';

                    const tbody = document.getElementById('subTableBody');
                    if (allSubsCache.length === 0) {
                        tbody.innerHTML = '<tr><td colspan="7" class="text-center py-4 text-muted">No subscriptions yet.</td></tr>';
                        return;
                    }
                    tbody.innerHTML = allSubsCache.map(s => {
                        let badgeClass = 'badge-active';
                        if (s.status === 'trial') badgeClass = 'badge-trial';
                        if (s.status === 'paused') badgeClass = 'badge-paused';
                        if (s.status === 'cancelled') badgeClass = 'badge-cancelled';
                        if (s.status === 'past_due') badgeClass = 'badge-past_due';

                        return `
                            <tr>
                                <td class="fw-bold ps-4">#${s.id}</td>
                                <td>Customer #${s.customer_id}</td>
                                <td>Plan #${s.plan_id}</td>
                                <td><span class="badge ${badgeClass} px-2 py-1">${s.status.toUpperCase()}</span></td>
                                <td>${s.current_period_end ? s.current_period_end.substring(0, 10) : '-'}</td>
                                <td>${s.cancel_at_period_end ? '<span class="badge bg-warning text-dark">Scheduled</span>' : 'No'}</td>
                                <td class="text-end pe-4">
                                    <button class="btn btn-sm btn-outline-primary me-1" onclick="openSubHistoryModal(${s.id})"><i class="bi bi-clock-history"></i> History</button>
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
                    headers: {'Content-Type': 'application/json', 'Authorization': `Bearer ${currentToken}`},
                    body: JSON.stringify({
                        customer_id: parseInt(document.getElementById('subCustId').value),
                        plan_id: parseInt(document.getElementById('subPlanId').value),
                        start_with_trial: document.getElementById('subWithTrial').checked,
                    })
                });
                if (res.ok) {
                    bootstrap.Modal.getInstance(document.getElementById('createSubModal')).hide();
                    refreshDashboardData();
                } else {
                    const data = await res.json();
                    alert(data.detail || 'Subscription creation failed');
                }
            });

            async function pauseSub(id) {
                await fetch(`/api/v1/subscriptions/${id}/pause`, {method: 'POST', headers: {'Authorization': `Bearer ${currentToken}`}});
                refreshDashboardData();
            }
            async function resumeSub(id) {
                await fetch(`/api/v1/subscriptions/${id}/resume`, {method: 'POST', headers: {'Authorization': `Bearer ${currentToken}`}});
                refreshDashboardData();
            }
            async function cancelSub(id) {
                if (!confirm('Cancel subscription immediately with proration refund?')) return;
                await fetch(`/api/v1/subscriptions/${id}/cancel`, {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json', 'Authorization': `Bearer ${currentToken}`},
                    body: JSON.stringify({immediate: true, reason: 'Dashboard cancellation'})
                });
                refreshDashboardData();
            }

            // ------------------ MILESTONE 3: AUDIT LOGS & BILLING HISTORY ------------------
            function openCustomerHistoryTab(customerId) {
                switchTab('nav-tab-audit');
                populateAuditCustomerDropdown(customerId);
                loadCustomerHistoryAndSummary();
                loadAuditLogs();
            }

            function loadAuditTab() {
                populateAuditCustomerDropdown();
                loadCustomerHistoryAndSummary();
                loadAuditLogs();
            }

            function populateAuditCustomerDropdown(selectedId = null) {
                const sel = document.getElementById('auditCustomerSelect');
                if (!sel) return;
                const currentVal = selectedId || sel.value;
                if (allCustomersCache.length === 0) {
                    sel.innerHTML = '<option value="">No customers found</option>';
                    return;
                }
                sel.innerHTML = allCustomersCache.map(c =>
                    `<option value="${c.id}">${c.name} (${c.company || c.email})</option>`
                ).join('');
                if (currentVal && allCustomersCache.some(c => c.id == currentVal)) {
                    sel.value = currentVal;
                }
            }

            async function loadCustomerHistoryAndSummary() {
                const custId = document.getElementById('auditCustomerSelect').value;
                const timelineEl = document.getElementById('customerTimelineList');
                if (!custId) {
                    timelineEl.innerHTML = '<div class="text-center py-4 text-muted small">Select a customer to view their billing timeline.</div>';
                    return;
                }

                try {
                    const [histRes, sumRes] = await Promise.all([
                        fetch(`/api/v1/customers/${custId}/billing-history`, { headers: { 'Authorization': `Bearer ${currentToken}` } }),
                        fetch(`/api/v1/customers/${custId}/activity-summary`, { headers: { 'Authorization': `Bearer ${currentToken}` } })
                    ]);

                    if (sumRes.ok) {
                        const s = await sumRes.json();
                        document.getElementById('summaryCustomerTitle').textContent = s.customer_name || 'Customer Summary';
                        document.getElementById('sumInvoices').textContent = s.total_invoices;
                        document.getElementById('sumPaidCount').textContent = s.total_paid;
                        document.getElementById('sumPaidAmount').textContent = `₹${parseFloat(s.total_amount_paid || 0).toFixed(2)}`;
                        document.getElementById('sumFailed').textContent = s.failed_payments;
                        document.getElementById('sumRefunds').textContent = s.refunds;
                    }

                    if (histRes.ok) {
                        const h = await histRes.json();
                        if (!h.timeline || h.timeline.length === 0) {
                            timelineEl.innerHTML = '<div class="text-center py-4 text-muted small">No billing events recorded for this customer yet.</div>';
                        } else {
                            timelineEl.innerHTML = h.timeline.map(ev => `
                                <div class="stream-item">
                                    <div class="stream-left">
                                        <div class="stream-icon ${ev.event_type.includes('paid') || ev.event_type.includes('received') ? 'success' : 'indigo'}">
                                            <i class="bi bi-clock-history"></i>
                                        </div>
                                        <div>
                                            <div class="stream-title">${ev.title}</div>
                                            <div class="stream-meta">${ev.description}</div>
                                        </div>
                                    </div>
                                    <div class="stream-right">
                                        <div class="fw-bold" style="font-size:12px;">${ev.timestamp ? ev.timestamp.substring(0, 10) : '-'}</div>
                                        <div class="stream-meta">${ev.performed_by}</div>
                                    </div>
                                </div>
                            `).join('');
                        }
                    }
                } catch(e) {
                    console.error(e);
                }
            }

            async function loadAuditLogs() {
                const entityType = document.getElementById('auditFilterEntity').value;
                const action = document.getElementById('auditFilterAction').value.trim();
                const startDate = document.getElementById('auditFilterStart').value;
                const endDate = document.getElementById('auditFilterEnd').value;

                let url = '/api/v1/audit-logs?';
                if (entityType) url += `entity_type=${encodeURIComponent(entityType)}&`;
                if (action) url += `action=${encodeURIComponent(action)}&`;
                if (startDate) url += `start_date=${encodeURIComponent(startDate)}&`;
                if (endDate) url += `end_date=${encodeURIComponent(endDate)}&`;

                try {
                    const res = await fetch(url, { headers: { 'Authorization': `Bearer ${currentToken}` } });
                    const logs = await res.json();
                    const tbody = document.getElementById('auditLogsTableBody');
                    if (!Array.isArray(logs) || logs.length === 0) {
                        tbody.innerHTML = '<tr><td colspan="5" class="text-center py-4 text-muted">No audit logs match the selected filters.</td></tr>';
                        return;
                    }
                    tbody.innerHTML = logs.map(l => `
                        <tr>
                            <td class="small font-monospace">${l.created_at ? l.created_at.substring(0, 16).replace('T', ' ') : '-'}</td>
                            <td><span class="badge bg-primary bg-opacity-10 text-primary">${l.action}</span></td>
                            <td class="small">${l.entity_name} #${l.entity_id}</td>
                            <td class="small fw-semibold">${l.performed_by || 'system'}</td>
                            <td class="small text-muted font-monospace">${JSON.stringify(l.new_state || {})}</td>
                        </tr>
                    `).join('');
                } catch(e) {
                    console.error(e);
                }
            }

            async function openSubHistoryModal(subId) {
                const modalEl = document.getElementById('subHistoryModal');
                const bodyEl = document.getElementById('subHistoryBody');
                document.getElementById('subHistoryTitle').textContent = `Subscription #${subId} · Plan Change History`;
                bodyEl.innerHTML = '<div class="text-center py-4 text-muted">Loading subscription history...</div>';
                bootstrap.Modal.getOrCreateInstance(modalEl).show();

                try {
                    const res = await fetch(`/api/v1/subscriptions/${subId}/history`, {
                        headers: { 'Authorization': `Bearer ${currentToken}` }
                    });
                    if (!res.ok) {
                        bodyEl.innerHTML = '<div class="alert alert-danger small">Failed to load subscription history.</div>';
                        return;
                    }
                    const data = await res.json();
                    const changesHtml = (data.plan_changes || []).length > 0
                        ? data.plan_changes.map(pc => `
                            <div class="d-flex justify-content-between align-items-center p-2 rounded-3 bg-light mb-2">
                                <span class="fw-bold small">${pc.transition}</span>
                                <span class="text-muted small font-monospace">${pc.changed_at ? pc.changed_at.substring(0, 10) : '-'}</span>
                            </div>
                        `).join('')
                        : '<div class="text-muted small mb-3">No plan upgrades or downgrades recorded yet.</div>';

                    const eventsHtml = (data.lifecycle_events || []).map(ev => `
                        <li class="list-group-item px-0 d-flex justify-content-between small">
                            <span><strong>${ev.action}</strong> (${ev.performed_by})</span>
                            <span class="text-muted font-monospace">${ev.timestamp ? ev.timestamp.substring(0, 10) : '-'}</span>
                        </li>
                    `).join('');

                    bodyEl.innerHTML = `
                        <div class="p-3 rounded-3 bg-primary bg-opacity-10 mb-3">
                            <div class="small text-primary fw-bold text-uppercase">Current Plan</div>
                            <div class="fs-5 fw-bold">${data.current_plan.name} (&#8377;${parseFloat(data.current_plan.price).toFixed(2)}/${data.current_plan.billing_interval})</div>
                            <div class="small text-muted">Status: <strong>${data.status.toUpperCase()}</strong></div>
                        </div>
                        <h6 class="fw-bold small text-uppercase text-muted mb-2">Plan Changes</h6>
                        ${changesHtml}
                        <h6 class="fw-bold small text-uppercase text-muted mt-3 mb-2">Lifecycle Events</h6>
                        <ul class="list-group list-group-flush">${eventsHtml || '<li class="list-group-item px-0 text-muted small">No lifecycle transitions logged.</li>'}</ul>
                    `;
                } catch(e) {
                    bodyEl.innerHTML = '<div class="alert alert-danger small">Error loading subscription history.</div>';
                }
            }
        </script>
    </body>
    </html>
    """)
