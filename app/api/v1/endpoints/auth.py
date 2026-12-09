"""Authentication API endpoints and HTML pages (signup, signin, home)."""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import hash_password, verify_password, create_access_token
from app.core.auth import get_current_user
from app.models.user import User
from app.schemas.user import UserCreate, UserLogin, TokenResponse, UserResponse

router = APIRouter(tags=["User Authentication"])


# -------------------------------------------------------------
# REST Auth Endpoints (JWT & RBAC)
# -------------------------------------------------------------
@router.post("/auth/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def signup(user_in: UserCreate, db: Session = Depends(get_db)):
    """Register a new user account with role-based access control and return JWT access token."""
    existing = db.query(User).filter(User.email == user_in.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="User with this email already exists")

    role = (user_in.role or "customer").lower()
    if role not in ["admin", "billing_manager", "customer"]:
        role = "customer"

    user = User(
        email=user_in.email,
        full_name=user_in.full_name,
        hashed_password=hash_password(user_in.password),
        is_active=True,
        role=role,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    # Automatic profile binding for customer role
    if role == "customer":
        from app.models.billing import Customer
        existing_cust = db.query(Customer).filter(Customer.email == user.email).first()
        if not existing_cust:
            cust = Customer(
                user_id=user.id,
                created_by_user_id=user.id,
                email=user.email,
                name=user.full_name,
                currency="INR",
            )
            db.add(cust)
            db.commit()
        else:
            existing_cust.user_id = user.id
            db.commit()

    token = create_access_token(subject=user.email)
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


@router.post("/auth/signin", response_model=TokenResponse)
def signin(user_in: UserLogin, db: Session = Depends(get_db)):
    """Authenticate existing user credentials and return JWT access token."""
    user = db.query(User).filter(User.email == user_in.email).first()
    if not user or not verify_password(user_in.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
        )

    if not user.is_active:
        raise HTTPException(status_code=400, detail="User account is deactivated")

    token = create_access_token(subject=user.email)
    return TokenResponse(
        access_token=token,
        token_type="bearer",
        user=UserResponse.model_validate(user),
    )


@router.get("/auth/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    """Retrieve current authenticated user profile."""
    return current_user


@router.get("/auth/permissions", response_model=dict)
def get_user_permissions(current_user: User = Depends(get_current_user)):
    """Retrieve RBAC privileges and capabilities for the current user."""
    is_admin = current_user.is_superuser or current_user.role == "admin"
    is_billing = is_admin or current_user.role == "billing_manager"
    return {
        "user_id": current_user.id,
        "email": current_user.email,
        "full_name": current_user.full_name,
        "role": current_user.role,
        "is_superuser": current_user.is_superuser,
        "capabilities": {
            "manage_plans": is_admin,
            "manage_customers": is_admin or is_billing,
            "manage_subscriptions": is_admin or is_billing,
            "generate_invoices": is_admin or is_billing,
            "trigger_billing_cycle": is_admin,
            "view_invoices": True,
            "download_pdf": True,
        },
    }


# -------------------------------------------------------------
# Interactive Frontend HTML Pages: Home (Reference Layout & Minimalist Aesthetic)
# -------------------------------------------------------------
@router.get("/home", response_class=HTMLResponse)
def home_page():
    """Serve Apex Ledger Sign In as the primary entry page."""
    return signin_page()


@router.get("/signup", response_class=HTMLResponse)
def signup_page():
    """Signup page styled to match Apex Ledger institutional fintech design."""
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Create Account · Apex Ledger</title>
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">
        <style>
            :root {
                --primary: #4f46e5;
                --primary-hover: #4338ca;
                --bg-body: #f5f8fe;
                --border-subtle: #e2e8f0;
                --text-dark: #0f172a;
                --text-muted: #64748b;
            }
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body {
                font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                background-color: var(--bg-body);
                color: var(--text-dark);
                min-height: 100vh;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                -webkit-font-smoothing: antialiased;
            }
            header {
                padding: 24px 48px;
                display: flex;
                align-items: center;
                justify-content: space-between;
            }
            .brand-logo {
                display: flex;
                align-items: center;
                gap: 10px;
                text-decoration: none;
                color: var(--text-dark);
                font-weight: 700;
                font-size: 20px;
                letter-spacing: -0.02em;
            }
            .logo-icon {
                width: 34px;
                height: 34px;
                background: linear-gradient(135deg, #4f46e5, #6366f1);
                border-radius: 9px;
                display: flex;
                align-items: center;
                justify-content: center;
                color: white;
                box-shadow: 0 4px 10px rgba(79, 70, 229, 0.25);
            }
            main {
                flex: 1;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 16px 24px 32px;
            }
            .auth-card {
                width: 100%;
                max-width: 460px;
                background: #ffffff;
                border: 1px solid var(--border-subtle);
                border-radius: 22px;
                padding: 36px 40px;
                box-shadow: 0 20px 40px -15px rgba(15, 23, 42, 0.06);
            }
            .protocol-tag {
                font-size: 11px;
                font-weight: 700;
                color: var(--primary);
                letter-spacing: 0.08em;
                text-transform: uppercase;
                margin-bottom: 8px;
                display: block;
            }
            .form-title {
                font-size: 24px;
                font-weight: 700;
                letter-spacing: -0.025em;
                margin-bottom: 6px;
            }
            .form-sub {
                font-size: 13.5px;
                color: var(--text-muted);
                margin-bottom: 22px;
            }
            .input-group-custom { margin-bottom: 14px; }
            .input-label {
                display: block;
                font-size: 12.5px;
                font-weight: 600;
                color: #334155;
                margin-bottom: 6px;
            }
            .form-input {
                width: 100%;
                padding: 11px 14px;
                background: #f8fafc;
                border: 1px solid var(--border-subtle);
                border-radius: 10px;
                font-size: 13.5px;
                color: var(--text-dark);
                font-family: inherit;
            }
            .form-input:focus {
                outline: none;
                background: #ffffff;
                border-color: var(--primary);
                box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.12);
            }
            .submit-btn {
                width: 100%;
                margin-top: 8px;
                padding: 13px;
                background: linear-gradient(135deg, #4f46e5, #4338ca);
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 14px;
                font-weight: 600;
                cursor: pointer;
                box-shadow: 0 4px 14px rgba(79, 70, 229, 0.35);
            }
            .submit-btn:hover { background: linear-gradient(135deg, #4338ca, #3730a3); }
            .alert-box {
                padding: 10px 14px;
                border-radius: 8px;
                font-size: 12.5px;
                margin-bottom: 16px;
                display: none;
            }
            .alert-error { background: #fef2f2; border: 1px solid #fecaca; color: #b91c1c; display: block; }
            .alert-success { background: #f0fdf4; border: 1px solid #bbf7d0; color: #15803d; display: block; }
            .signin-link {
                text-align: center;
                font-size: 13px;
                color: var(--text-muted);
                margin-top: 18px;
            }
            .signin-link a { color: var(--primary); font-weight: 600; text-decoration: none; }
            footer {
                padding: 20px 48px;
                display: flex;
                justify-content: space-between;
                font-size: 12px;
                color: #94a3b8;
            }
        </style>
    </head>
    <body>
        <header>
            <a href="/signin" class="brand-logo">
                <div class="logo-icon">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M3 21h18"></path><path d="M3 10h18"></path><path d="M5 6l7-3 7 3"></path>
                        <path d="M4 10v11"></path><path d="M20 10v11"></path>
                    </svg>
                </div>
                <span>Apex Ledger</span>
            </a>
            <a href="/signin" style="color: var(--primary); font-size: 13.5px; font-weight: 600; text-decoration: none;">Sign in &rarr;</a>
        </header>

        <main>
            <div class="auth-card">
                <span class="protocol-tag">Organization Onboarding</span>
                <h1 class="form-title">Create your account</h1>
                <p class="form-sub">Provision an isolated workspace for subscriptions, proration, and invoicing.</p>
                <div id="alertBox" class="alert-box"></div>
                <form id="signupForm">
                    <div class="input-group-custom">
                        <label class="input-label" for="fullName">Full Name</label>
                        <input type="text" id="fullName" class="form-input" required placeholder="Sarah Connor">
                    </div>
                    <div class="input-group-custom">
                        <label class="input-label" for="email">Work Email</label>
                        <input type="email" id="email" class="form-input" required placeholder="sarah@apextech.com">
                    </div>
                    <div class="input-group-custom">
                        <label class="input-label" for="password">Master Password</label>
                        <input type="password" id="password" class="form-input" required minlength="6" placeholder="Min 6 characters">
                    </div>
                    <div class="input-group-custom">
                        <label class="input-label" for="role">Role Clearance</label>
                        <select id="role" class="form-input">
                            <option value="customer" selected>Customer (Self-Service)</option>
                            <option value="billing_manager">Billing Manager (Subscriptions &amp; Invoices)</option>
                            <option value="admin">Administrator (Full Access)</option>
                        </select>
                    </div>
                    <button type="submit" class="submit-btn" id="submitBtn">Create Workspace Account &rarr;</button>
                </form>
                <div class="signin-link">
                    Already have an account? <a href="/signin">Sign in to Apex Ledger</a>
                </div>
            </div>
        </main>

        <footer>
            <span>Bank-Grade Security Protocol</span>
            <span>&copy; 2025 Apex Ledger Technologies Inc. All rights reserved.</span>
        </footer>

        <script>
            document.getElementById('signupForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const btn = document.getElementById('submitBtn');
                const box = document.getElementById('alertBox');
                btn.disabled = true;
                btn.textContent = 'Creating account...';
                box.className = 'alert-box';

                try {
                    const res = await fetch('/api/v1/auth/signup', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({
                            full_name: document.getElementById('fullName').value.trim(),
                            email: document.getElementById('email').value.trim(),
                            password: document.getElementById('password').value,
                            role: document.getElementById('role').value,
                        })
                    });
                    const data = await res.json();
                    if (res.ok) {
                        localStorage.setItem('access_token', data.access_token);
                        localStorage.setItem('user', JSON.stringify(data.user));
                        box.className = 'alert-box alert-success';
                        box.textContent = 'Account created! Navigating to dashboard...';
                        setTimeout(() => window.location.href = '/dashboard', 600);
                    } else {
                        box.className = 'alert-box alert-error';
                        box.textContent = data.detail || 'Signup failed';
                        btn.disabled = false;
                        btn.textContent = 'Create Workspace Account →';
                    }
                } catch(err) {
                    box.className = 'alert-box alert-error';
                    box.textContent = 'Network error connecting to backend authentication cluster.';
                    btn.disabled = false;
                    btn.textContent = 'Create Workspace Account →';
                }
            });
        </script>
    </body>
    </html>
    """)


@router.get("/signin", response_class=HTMLResponse)
@router.get("/login", response_class=HTMLResponse)
def signin_page():
    """Signin page styled exactly to Apex Ledger institutional fintech design."""
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Sign in to Apex Ledger · Institutional Billing Telemetry</title>
        <link rel="preconnect" href="https://fonts.googleapis.com">
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
        <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@500;600&display=swap" rel="stylesheet">
        <style>
            :root {
                --primary: #4f46e5;
                --primary-hover: #4338ca;
                --bg-body: #f5f8fe;
                --navy-card: #151f32;
                --border-subtle: #e2e8f0;
                --text-dark: #0f172a;
                --text-muted: #64748b;
                --accent-green: #10b981;
                --accent-cyan: #06b6d4;
            }

            * {
                box-sizing: border-box;
                margin: 0;
                padding: 0;
            }

            body {
                font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                background-color: var(--bg-body);
                color: var(--text-dark);
                min-height: 100vh;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                -webkit-font-smoothing: antialiased;
            }

            /* Header */
            header {
                padding: 24px 48px;
                display: flex;
                align-items: center;
                justify-content: space-between;
            }

            .brand-group {
                display: flex;
                align-items: center;
                gap: 16px;
            }

            .brand-logo {
                display: flex;
                align-items: center;
                gap: 10px;
                text-decoration: none;
                color: var(--text-dark);
                font-weight: 700;
                font-size: 20px;
                letter-spacing: -0.02em;
            }

            .logo-icon {
                width: 34px;
                height: 34px;
                background: linear-gradient(135deg, #4f46e5, #6366f1);
                border-radius: 9px;
                display: flex;
                align-items: center;
                justify-content: center;
                color: white;
                box-shadow: 0 4px 10px rgba(79, 70, 229, 0.25);
            }

            .cert-badge {
                display: inline-flex;
                align-items: center;
                gap: 6px;
                padding: 4px 10px;
                background: #eef2ff;
                border: 1px solid #c7d2fe;
                border-radius: 20px;
                font-size: 11px;
                font-weight: 700;
                color: #4338ca;
                letter-spacing: 0.04em;
                text-transform: uppercase;
            }

            .nav-links {
                display: flex;
                align-items: center;
                gap: 24px;
            }

            .nav-links a {
                color: var(--text-muted);
                text-decoration: none;
                font-size: 14px;
                font-weight: 500;
                transition: color 0.15s;
            }

            .nav-links a:hover {
                color: var(--text-dark);
            }

            .user-avatar {
                width: 32px;
                height: 32px;
                border-radius: 50%;
                background: #1e293b;
                color: white;
                display: flex;
                align-items: center;
                justify-content: center;
            }

            /* Main Layout */
            main {
                flex: 1;
                display: flex;
                align-items: center;
                justify-content: center;
                padding: 16px 24px 32px;
            }

            .auth-container {
                width: 100%;
                max-width: 1080px;
                background: #ffffff;
                border-radius: 24px;
                border: 1px solid rgba(226, 232, 240, 0.9);
                box-shadow: 0 20px 40px -15px rgba(15, 23, 42, 0.05), 0 0 1px 1px rgba(226, 232, 240, 0.6);
                display: grid;
                grid-template-columns: 440px 1fr;
                overflow: hidden;
            }

            /* Left Column: Dark Institutional Telemetry */
            .left-column {
                background: linear-gradient(165deg, #131b2e 0%, #0d1322 100%);
                padding: 40px 36px;
                color: #ffffff;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                position: relative;
                border-right: 1px solid rgba(255, 255, 255, 0.06);
            }

            .status-pill {
                display: inline-flex;
                align-items: center;
                gap: 8px;
                padding: 5px 12px;
                background: rgba(16, 185, 129, 0.12);
                border: 1px solid rgba(16, 185, 129, 0.3);
                border-radius: 20px;
                font-size: 11px;
                font-weight: 700;
                color: #34d399;
                letter-spacing: 0.05em;
                text-transform: uppercase;
                margin-bottom: 24px;
                width: fit-content;
            }

            .status-dot {
                width: 7px;
                height: 7px;
                border-radius: 50%;
                background-color: #10b981;
                box-shadow: 0 0 8px #10b981;
            }

            .section-tag {
                font-size: 11px;
                font-weight: 700;
                color: #818cf8;
                letter-spacing: 0.1em;
                text-transform: uppercase;
                margin-bottom: 8px;
            }

            .headline {
                font-size: 27px;
                font-weight: 700;
                line-height: 1.25;
                letter-spacing: -0.025em;
                margin-bottom: 14px;
                color: #ffffff;
            }

            .sub-prose {
                font-size: 13.5px;
                color: #94a3b8;
                line-height: 1.55;
                margin-bottom: 30px;
            }

            /* Live Chart Card */
            .telemetry-card {
                background: rgba(255, 255, 255, 0.035);
                border: 1px solid rgba(255, 255, 255, 0.08);
                border-radius: 16px;
                padding: 20px;
                margin-bottom: 28px;
                backdrop-filter: blur(10px);
            }

            .telemetry-meta {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 8px;
            }

            .meta-label {
                font-size: 11px;
                font-weight: 700;
                color: #64748b;
                letter-spacing: 0.05em;
                text-transform: uppercase;
            }

            .meta-trend {
                font-size: 11px;
                font-weight: 700;
                color: #34d399;
                background: rgba(16, 185, 129, 0.12);
                padding: 2px 7px;
                border-radius: 6px;
            }

            .metric-amount {
                font-size: 26px;
                font-weight: 800;
                letter-spacing: -0.02em;
                color: #ffffff;
                display: flex;
                align-items: baseline;
                gap: 6px;
                margin-bottom: 14px;
            }

            .metric-amount span {
                font-size: 11px;
                color: #64748b;
                font-weight: 600;
            }

            .chart-svg {
                width: 100%;
                height: 48px;
                display: block;
            }

            .chart-axis {
                display: flex;
                justify-content: space-between;
                font-size: 10px;
                font-family: 'JetBrains Mono', monospace;
                color: #64748b;
                margin-top: 8px;
            }

            .live-now {
                color: #22d3ee;
                font-weight: 600;
                display: flex;
                align-items: center;
                gap: 4px;
            }

            .compliance-footer {
                border-top: 1px solid rgba(255, 255, 255, 0.08);
                padding-top: 18px;
            }

            .compliance-badges {
                display: flex;
                align-items: center;
                gap: 8px;
                font-size: 11px;
                font-weight: 700;
                color: #94a3b8;
                letter-spacing: 0.03em;
                margin-bottom: 4px;
            }

            .compliance-note {
                font-size: 11px;
                color: #64748b;
            }

            /* Right Column: Sign In Form */
            .right-column {
                padding: 44px 48px;
                display: flex;
                flex-direction: column;
                justify-content: space-between;
                background: #ffffff;
            }

            .form-header-badge {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 12px;
            }

            .protocol-tag {
                font-size: 11px;
                font-weight: 700;
                color: var(--primary);
                letter-spacing: 0.08em;
                text-transform: uppercase;
            }

            .version-pill {
                font-size: 11px;
                font-family: 'JetBrains Mono', monospace;
                font-weight: 600;
                color: var(--text-muted);
                background: #f1f5f9;
                padding: 3px 8px;
                border-radius: 6px;
            }

            .form-title {
                font-size: 24px;
                font-weight: 700;
                color: var(--text-dark);
                letter-spacing: -0.025em;
                margin-bottom: 6px;
            }

            .form-sub {
                font-size: 13.5px;
                color: var(--text-muted);
                margin-bottom: 24px;
            }

            /* Social / SSO Grid */
            .sso-grid {
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 12px;
                margin-bottom: 20px;
            }

            .sso-btn {
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 8px;
                padding: 10px 14px;
                background: #ffffff;
                border: 1px solid var(--border-subtle);
                border-radius: 10px;
                font-size: 13px;
                font-weight: 600;
                color: #334155;
                cursor: pointer;
                transition: all 0.15s;
            }

            .sso-btn:hover {
                background: #f8fafc;
                border-color: #cbd5e1;
            }

            /* Divider */
            .divider {
                display: flex;
                align-items: center;
                gap: 14px;
                margin-bottom: 20px;
            }

            .divider-line {
                flex: 1;
                height: 1px;
                background: #e2e8f0;
            }

            .divider-text {
                font-size: 10.5px;
                font-weight: 700;
                color: #94a3b8;
                letter-spacing: 0.06em;
                text-transform: uppercase;
            }

            /* Form Inputs */
            .input-group-custom {
                margin-bottom: 16px;
            }

            .label-row {
                display: flex;
                justify-content: space-between;
                align-items: center;
                margin-bottom: 6px;
            }

            .input-label {
                font-size: 12.5px;
                font-weight: 600;
                color: #334155;
            }

            .label-side {
                font-size: 11.5px;
                color: #94a3b8;
                text-decoration: none;
                font-weight: 500;
            }

            .label-side:hover {
                color: var(--primary);
            }

            .input-box {
                position: relative;
                display: flex;
                align-items: center;
            }

            .input-icon-left {
                position: absolute;
                left: 14px;
                color: #94a3b8;
                pointer-events: none;
                display: flex;
                align-items: center;
            }

            .input-icon-right {
                position: absolute;
                right: 14px;
                color: #94a3b8;
                cursor: pointer;
                background: none;
                border: none;
                display: flex;
                align-items: center;
                padding: 0;
            }

            .input-icon-right:hover {
                color: var(--text-dark);
            }

            .form-input {
                width: 100%;
                padding: 11px 40px;
                background: #f8fafc;
                border: 1px solid var(--border-subtle);
                border-radius: 10px;
                font-size: 13.5px;
                color: var(--text-dark);
                transition: all 0.15s;
                font-family: inherit;
            }

            .form-input:focus {
                outline: none;
                background: #ffffff;
                border-color: var(--primary);
                box-shadow: 0 0 0 3px rgba(79, 70, 229, 0.12);
            }

            /* Checkbox */
            .remember-row {
                display: flex;
                align-items: center;
                gap: 8px;
                margin-bottom: 22px;
            }

            .remember-row input[type="checkbox"] {
                width: 15px;
                height: 15px;
                border-radius: 4px;
                accent-color: var(--primary);
                cursor: pointer;
            }

            .remember-row label {
                font-size: 12px;
                color: #64748b;
                cursor: pointer;
            }

            /* Submit Button */
            .submit-btn {
                width: 100%;
                padding: 13px;
                background: linear-gradient(135deg, #4f46e5, #4338ca);
                color: white;
                border: none;
                border-radius: 10px;
                font-size: 14px;
                font-weight: 600;
                cursor: pointer;
                display: flex;
                align-items: center;
                justify-content: center;
                gap: 8px;
                box-shadow: 0 4px 14px rgba(79, 70, 229, 0.35);
                transition: all 0.15s;
            }

            .submit-btn:hover {
                background: linear-gradient(135deg, #4338ca, #3730a3);
                box-shadow: 0 6px 18px rgba(79, 70, 229, 0.4);
                transform: translateY(-1px);
            }

            .submit-btn:disabled {
                opacity: 0.7;
                cursor: not-allowed;
                transform: none;
            }

            /* Fast demo credentials helper */
            .demo-pills {
                display: flex;
                align-items: center;
                gap: 8px;
                margin-top: 14px;
            }

            .demo-pill {
                font-size: 11px;
                font-weight: 600;
                padding: 4px 10px;
                background: #f1f5f9;
                border: 1px solid #e2e8f0;
                border-radius: 6px;
                color: #475569;
                cursor: pointer;
                transition: all 0.15s;
            }

            .demo-pill:hover {
                background: #e2e8f0;
                color: #0f172a;
            }

            /* Links */
            .signup-text {
                text-align: center;
                font-size: 13px;
                color: #64748b;
                margin-top: 18px;
            }

            .signup-text a {
                color: var(--primary);
                font-weight: 600;
                text-decoration: none;
            }

            .signup-text a:hover {
                text-decoration: underline;
            }

            /* Security Badge Banner */
            .security-banner {
                margin-top: 24px;
                padding: 10px 14px;
                background: #f8fafc;
                border: 1px solid var(--border-subtle);
                border-radius: 8px;
                display: flex;
                justify-content: space-between;
                align-items: center;
                font-size: 11px;
                color: #64748b;
            }

            .security-banner .left {
                display: flex;
                align-items: center;
                gap: 6px;
                font-family: 'JetBrains Mono', monospace;
            }

            /* Alert Box */
            .alert-box {
                padding: 10px 14px;
                border-radius: 8px;
                font-size: 12.5px;
                margin-bottom: 16px;
                display: none;
            }

            .alert-error {
                background: #fef2f2;
                border: 1px solid #fecaca;
                color: #b91c1c;
                display: block;
            }

            .alert-success {
                background: #f0fdf4;
                border: 1px solid #bbf7d0;
                color: #15803d;
                display: block;
            }

            /* Footer */
            footer {
                padding: 20px 48px;
                display: flex;
                justify-content: space-between;
                align-items: center;
                font-size: 12px;
                color: #94a3b8;
            }

            .footer-protocol {
                display: flex;
                align-items: center;
                gap: 6px;
            }

            /* Responsive */
            @media (max-width: 992px) {
                .auth-container {
                    grid-template-columns: 1fr;
                    max-width: 480px;
                }
                .left-column {
                    display: none;
                }
                .right-column {
                    padding: 32px 24px;
                }
                header, footer {
                    padding: 16px 20px;
                }
            }
        </style>
    </head>
    <body>

        <!-- Header -->
        <header>
            <div class="brand-group">
                <a href="/home" class="brand-logo">
                    <div class="logo-icon">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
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
            </div>

            <div class="nav-links">
                <a href="/docs" target="_blank">API Documentation</a>
                <a href="/signup" style="color: var(--primary); font-weight: 600;">Create account</a>
            </div>
        </header>

        <!-- Main Auth Container -->
        <main>
            <div class="auth-container">
                <!-- Left Column: Clean Product Use Case -->
                <div class="left-column">
                    <div>
                        <div class="section-tag">Subscription &amp; Billing Platform</div>
                        <h2 class="headline">Subscription billing that runs itself.</h2>
                        <p class="sub-prose">
                            Manage recurring plans, customer lifecycles, mid-cycle proration, and tax-compliant invoices in one unified workspace.
                        </p>

                        <div style="display: flex; flex-direction: column; gap: 14px; margin-top: 8px;">
                            <div class="telemetry-card" style="margin-bottom: 0; padding: 14px 16px; display: flex; align-items: flex-start; gap: 12px;">
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#34d399" stroke-width="2.2" style="flex-shrink:0; margin-top:2px;"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline></svg>
                                <div>
                                    <div style="font-size: 13.5px; font-weight: 700; color: #ffffff; margin-bottom: 2px;">Lifecycle State Machine</div>
                                    <div style="font-size: 12px; color: #94a3b8; line-height: 1.45;">Enforced transitions across Trial, Active, Past Due, and Cancelled states.</div>
                                </div>
                            </div>

                            <div class="telemetry-card" style="margin-bottom: 0; padding: 14px 16px; display: flex; align-items: flex-start; gap: 12px;">
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#818cf8" stroke-width="2.2" style="flex-shrink:0; margin-top:2px;"><path d="M12 2v20M17 5H9.5a3.5 3.5 0 0 0 0 7h5a3.5 3.5 0 0 1 0 7H6"></path></svg>
                                <div>
                                    <div style="font-size: 13.5px; font-weight: 700; color: #ffffff; margin-bottom: 2px;">Fair Mid-Cycle Proration</div>
                                    <div style="font-size: 12px; color: #94a3b8; line-height: 1.45;">Automatic credit and debit calculations when customers upgrade or downgrade plans.</div>
                                </div>
                            </div>

                            <div class="telemetry-card" style="margin-bottom: 0; padding: 14px 16px; display: flex; align-items: flex-start; gap: 12px;">
                                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#22d3ee" stroke-width="2.2" style="flex-shrink:0; margin-top:2px;"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path><polyline points="14 2 14 8 20 8"></polyline><line x1="16" y1="13" x2="8" y2="13"></line><line x1="16" y1="17" x2="8" y2="17"></line></svg>
                                <div>
                                    <div style="font-size: 13.5px; font-weight: 700; color: #ffffff; margin-bottom: 2px;">Invoices, Payments &amp; Audit Trail</div>
                                    <div style="font-size: 12px; color: #94a3b8; line-height: 1.45;">Tax-calculated PDF invoices, payment webhooks, and complete customer billing history.</div>
                                </div>
                            </div>
                        </div>
                    </div>

                    <div class="compliance-footer">
                        <div class="compliance-note">
                            Role-based access &amp; isolated workspaces for Admins, Billing Managers, and Customers.
                        </div>
                    </div>
                </div>

                <!-- Right Column (Clean Sign In Form) -->
                <div class="right-column" style="justify-content: center;">
                    <div>
                        <h1 class="form-title">Sign in to Apex Ledger</h1>
                        <p class="form-sub">Enter your email and password to access your billing workspace.</p>

                        <div id="alertBox" class="alert-box"></div>

                        <!-- Form -->
                        <form id="signinForm">
                            <div class="input-group-custom">
                                <div class="label-row">
                                    <label class="input-label" for="email">Email Address</label>
                                </div>
                                <div class="input-box">
                                    <span class="input-icon-left">
                                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"></path><polyline points="22,6 12,13 2,6"></polyline></svg>
                                    </span>
                                    <input type="email" id="email" class="form-input" required placeholder="name@company.com">
                                </div>
                            </div>

                            <div class="input-group-custom">
                                <div class="label-row">
                                    <label class="input-label" for="password">Password</label>
                                </div>
                                <div class="input-box">
                                    <span class="input-icon-left">
                                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path></svg>
                                    </span>
                                    <input type="password" id="password" class="form-input" required placeholder="Enter your password">
                                    <button type="button" class="input-icon-right" id="togglePasswordBtn" title="Toggle visibility">
                                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" id="eyeIcon"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>
                                    </button>
                                </div>
                            </div>

                            <div class="remember-row">
                                <input type="checkbox" id="rememberMe" checked>
                                <label for="rememberMe">Keep me signed in on this device</label>
                            </div>

                            <button type="submit" class="submit-btn" id="submitBtn">
                                <span>Sign In to Workspace</span>
                                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="5" y1="12" x2="19" y2="12"></line><polyline points="12 5 19 12 12 19"></polyline></svg>
                            </button>
                        </form>

                        <div class="signup-text">
                            Don't have an account? <a href="/signup">Create an account</a>
                        </div>
                    </div>
                </div>
            </div>
        </main>

        <!-- Footer -->
        <footer style="justify-content: center;">
            <div>
                &copy; 2026 Apex Ledger &middot; Subscription &amp; Billing Platform
            </div>
        </footer>

        <script>
            // Password toggle
            const toggleBtn = document.getElementById('togglePasswordBtn');
            const passInput = document.getElementById('password');
            toggleBtn.addEventListener('click', () => {
                const isPass = passInput.type === 'password';
                passInput.type = isPass ? 'text' : 'password';
            });

            // Quick Demo Fill
            function fillDemo(email, pass) {
                document.getElementById('email').value = email;
                document.getElementById('password').value = pass;
            }

            // Authentication submit logic
            document.getElementById('signinForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const btn = document.getElementById('submitBtn');
                const alertBox = document.getElementById('alertBox');
                btn.disabled = true;
                btn.innerHTML = 'Verifying credentials...';
                alertBox.className = 'alert-box';

                const email = document.getElementById('email').value.trim();
                const password = document.getElementById('password').value;

                try {
                    const res = await fetch('/api/v1/auth/signin', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({ email, password })
                    });
                    const data = await res.json();
                    if (res.ok) {
                        localStorage.setItem('access_token', data.access_token);
                        localStorage.setItem('user', JSON.stringify(data.user));
                        alertBox.className = 'alert-box alert-success';
                        alertBox.textContent = 'Identity authenticated. Redirecting to workspace telemetry...';
                        setTimeout(() => window.location.href = '/dashboard', 600);
                    } else {
                        alertBox.className = 'alert-box alert-error';
                        alertBox.textContent = data.detail || 'Authentication failed. Please verify credentials.';
                        btn.disabled = false;
                        btn.innerHTML = '<span>Sign In to Workspace</span><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="5" y1="12" x2="19" y2="12"></line><polyline points="12 5 19 12 12 19"></polyline></svg>';
                    }
                } catch(err) {
                    alertBox.className = 'alert-box alert-error';
                    alertBox.textContent = 'Network error connecting to backend authentication cluster.';
                    btn.disabled = false;
                    btn.innerHTML = '<span>Sign In to Workspace</span><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="5" y1="12" x2="19" y2="12"></line><polyline points="12 5 19 12 12 19"></polyline></svg>';
                }
            });
        </script>
    </body>
    </html>
    """)
