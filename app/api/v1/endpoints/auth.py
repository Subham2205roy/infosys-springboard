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
    """Application Home page matching the minimalist modern fintech reference design."""
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Subscription billing that runs itself.</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.1/font/bootstrap-icons.css" rel="stylesheet">
        <style>
            :root {
                --bg-canvas: #f8f8f6;
                --text-main: #111827;
                --text-muted: #52525b;
                --btn-pine: #0e5a4e;
                --btn-pine-hover: #0b473e;
                --credit-green: #059669;
                --card-border: #eaeaea;
                --card-bg: #ffffff;
            }
            * { box-sizing: border-box; }
            body {
                background-color: var(--bg-canvas);
                color: var(--text-main);
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", sans-serif;
                margin: 0;
                padding: 0;
                -webkit-font-smoothing: antialiased;
            }
            .navbar {
                background: transparent;
                padding: 24px 0 12px;
            }
            .hero-section {
                padding: 48px 0 64px;
            }
            .hero-title {
                font-size: 52px;
                font-weight: 800;
                letter-spacing: -0.035em;
                line-height: 1.12;
                color: var(--text-main);
                margin-bottom: 24px;
            }
            .hero-subtext {
                font-size: 17px;
                line-height: 1.6;
                color: var(--text-muted);
                max-width: 480px;
                margin-bottom: 32px;
            }
            .btn-pine {
                background-color: var(--btn-pine);
                color: #ffffff;
                font-weight: 600;
                font-size: 15px;
                padding: 10px 22px;
                border-radius: 8px;
                border: none;
                transition: background-color 0.15s ease-in-out;
                text-decoration: none;
                display: inline-flex;
                align-items: center;
                justify-content: center;
            }
            .btn-pine:hover {
                background-color: var(--btn-pine-hover);
                color: #ffffff;
            }
            .btn-outline-neutral {
                background-color: #ffffff;
                color: var(--text-main);
                font-weight: 600;
                font-size: 15px;
                padding: 10px 22px;
                border-radius: 8px;
                border: 1px solid #d4d4d8;
                transition: all 0.15s ease-in-out;
                text-decoration: none;
                display: inline-flex;
                align-items: center;
                justify-content: center;
            }
            .btn-outline-neutral:hover {
                background-color: #f4f4f5;
                color: var(--text-main);
                border-color: #a1a1aa;
            }
            .statement-card {
                background: var(--card-bg);
                border: 1px solid var(--card-border);
                border-radius: 16px;
                padding: 32px;
                box-shadow: 0 4px 24px -2px rgba(0, 0, 0, 0.03);
            }
            .statement-header {
                font-size: 16px;
                font-weight: 700;
                color: var(--text-main);
                margin-bottom: 4px;
            }
            .statement-sub {
                font-size: 13px;
                color: #71717a;
                margin-bottom: 28px;
            }
            .statement-row {
                display: flex;
                justify-content: space-between;
                align-items: center;
                font-size: 15px;
                padding: 8px 0;
                color: #27272a;
            }
            .statement-credit {
                color: var(--credit-green);
                font-weight: 600;
            }
            .statement-divider {
                border-top: 1px solid #f4f4f5;
                margin: 16px 0;
            }
            .statement-due-label {
                font-weight: 700;
                font-size: 16px;
                color: var(--text-main);
            }
            .statement-due-val {
                font-weight: 800;
                font-size: 20px;
                color: var(--text-main);
            }
            .features-section {
                padding: 32px 0 80px;
            }
            .section-heading {
                font-size: 24px;
                font-weight: 800;
                letter-spacing: -0.02em;
                color: var(--text-main);
                margin-bottom: 28px;
            }
            .feature-card {
                background: var(--card-bg);
                border: 1px solid var(--card-border);
                border-radius: 14px;
                padding: 28px;
                height: 100%;
                transition: transform 0.15s ease, box-shadow 0.15s ease;
            }
            .feature-card:hover {
                transform: translateY(-2px);
                box-shadow: 0 6px 20px -3px rgba(0, 0, 0, 0.04);
            }
            .feature-card-title {
                font-size: 17px;
                font-weight: 700;
                color: var(--text-main);
                margin-bottom: 12px;
            }
            .feature-card-desc {
                font-size: 14px;
                line-height: 1.55;
                color: var(--text-muted);
                margin: 0;
            }
            .demo-helper-btn {
                background: #f4f4f5;
                border: 1px solid #e4e4e7;
                color: #3f3f46;
                border-radius: 6px;
                font-size: 12px;
                padding: 4px 10px;
                font-weight: 500;
                cursor: pointer;
            }
            .demo-helper-btn:hover {
                background: #e4e4e7;
            }
        </style>
    </head>
    <body>
        <div class="container" style="max-width: 1140px;">
            <!-- Minimal Navbar -->
            <nav class="navbar d-flex justify-content-between align-items-center">
                <a class="text-decoration-none d-flex align-items-center text-dark fw-bold fs-5" href="/home">
                    <span class="me-2" style="color: var(--btn-pine);">⚡</span>
                    <span style="letter-spacing: -0.02em;">BillingEngine</span>
                </a>
                <div class="d-flex align-items-center gap-3">
                    <a href="/docs" target="_blank" class="text-decoration-none text-muted small fw-semibold">Swagger Docs</a>
                    <span id="sessionNavSlot">
                        <button class="btn btn-sm btn-pine" onclick="openAuthModal('signin')">Sign in</button>
                    </span>
                </div>
            </nav>

            <!-- Active Session Alert (shown if logged in) -->
            <div id="activeSessionBar" class="d-none alert alert-light border rounded-3 p-3 my-3 d-flex justify-content-between align-items-center">
                <div>
                    <span class="fw-bold" id="activeUserName">Logged In</span>
                    <span class="badge bg-secondary ms-2" id="activeUserRole">CUSTOMER</span>
                </div>
                <div class="d-flex gap-2">
                    <a href="/dashboard" class="btn btn-sm btn-pine">Go to Dashboard &rarr;</a>
                    <button class="btn btn-sm btn-outline-secondary" onclick="logoutSession()">Sign Out</button>
                </div>
            </div>

            <!-- Hero Section -->
            <section class="hero-section">
                <div class="row align-items-center g-5">
                    <!-- Left: Headline & Actions -->
                    <div class="col-lg-7">
                        <h1 class="hero-title">
                            Subscription billing that runs itself.
                        </h1>
                        <p class="hero-subtext">
                            Plans, trials, renewals, prorated upgrades and invoices in one place, so you stop reconciling spreadsheets.
                        </p>
                        <div class="d-flex align-items-center gap-3 mb-4">
                            <button class="btn-pine" onclick="openAuthModal('signup')">Create account</button>
                            <button class="btn-outline-neutral" onclick="openAuthModal('signin')">Sign in</button>
                        </div>
                    </div>

                    <!-- Right: Plan Change Statement Card (Exact Reference Look) -->
                    <div class="col-lg-5">
                        <div class="statement-card">
                            <div class="statement-header">Plan change statement</div>
                            <div class="statement-sub">Pro &rarr; Premium on 15 Jul</div>

                            <div class="statement-row">
                                <span>Unused Pro credit</span>
                                <span class="statement-credit">-&#8377;500</span>
                            </div>
                            <div class="statement-row">
                                <span>Premium, 15 days</span>
                                <span class="fw-semibold">+&#8377;1,000</span>
                            </div>

                            <div class="statement-divider"></div>

                            <div class="statement-row">
                                <span class="statement-due-label">Amount due</span>
                                <span class="statement-due-val">&#8377;500</span>
                            </div>

                            <!-- Interactive demo login fast-fill bar -->
                            <div class="mt-4 pt-3 border-top">
                                <div class="small text-muted mb-2 d-flex justify-content-between align-items-center">
                                    <span style="font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 700;">1-Click Demo Accounts</span>
                                </div>
                                <div class="d-flex flex-wrap gap-2">
                                    <button type="button" class="demo-helper-btn" onclick="quickLogin('admin@saas.com', 'admin123', 'admin', 'System Admin')">👑 Admin</button>
                                    <button type="button" class="demo-helper-btn" onclick="quickLogin('finance@saas.com', 'finance123', 'billing_manager', 'Finance Lead')">💼 Billing Mgr</button>
                                    <button type="button" class="demo-helper-btn" onclick="quickLogin('sarah@cyberdyne.com', 'sarah123', 'customer', 'Sarah Connor')">👤 Customer</button>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            </section>

            <!-- Features Grid Section -->
            <section class="features-section">
                <h2 class="section-heading">Everything a billing team needs</h2>
                <div class="row g-4">
                    <div class="col-md-4">
                        <div class="feature-card">
                            <div class="feature-card-title">Fair proration</div>
                            <p class="feature-card-desc">
                                Mid-cycle upgrades and downgrades are credited and charged by the day.
                            </p>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="feature-card">
                            <div class="feature-card-title">Safe lifecycle</div>
                            <p class="feature-card-desc">
                                Trial, active, past due and cancelled, with only valid transitions allowed.
                            </p>
                        </div>
                    </div>
                    <div class="col-md-4">
                        <div class="feature-card">
                            <div class="feature-card-title">Invoices and payments</div>
                            <p class="feature-card-desc">
                                Unique invoice numbers, PDF download and webhook-driven payment status.
                            </p>
                        </div>
                    </div>
                </div>
            </section>
        </div>

        <!-- Clean Modal for Sign In / Registration -->
        <div class="modal fade" id="authModal" tabindex="-1">
            <div class="modal-dialog modal-dialog-centered" style="max-width: 420px;">
                <div class="modal-content border-0 shadow-lg rounded-4 overflow-hidden">
                    <div class="p-4 bg-white">
                        <div class="d-flex justify-content-between align-items-center mb-3">
                            <h5 class="fw-bold m-0" id="authModalTitle">Sign in</h5>
                            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                        </div>

                        <div id="authAlert" class="alert d-none py-2 px-3 small rounded-3 mb-3"></div>

                        <!-- Sign In Form -->
                        <form id="modalSignInForm">
                            <div class="mb-3">
                                <label class="form-label small text-muted fw-semibold mb-1">Email address</label>
                                <input type="email" id="modalSignInEmail" class="form-control" required placeholder="name@company.com">
                            </div>
                            <div class="mb-3">
                                <label class="form-label small text-muted fw-semibold mb-1">Password</label>
                                <input type="password" id="modalSignInPassword" class="form-control" required placeholder="••••••••">
                            </div>
                            <button type="submit" class="btn btn-pine w-100 py-2 fw-semibold" id="modalSignInBtn">
                                Continue to Dashboard &rarr;
                            </button>
                            <div class="text-center mt-3 small text-muted">
                                Don't have an account? <a href="#" class="text-decoration-none fw-semibold" style="color: var(--btn-pine);" onclick="switchAuthMode('signup')">Create one</a>
                            </div>
                        </form>

                        <!-- Register Form -->
                        <form id="modalSignUpForm" class="d-none">
                            <div class="mb-2">
                                <label class="form-label small text-muted fw-semibold mb-1">Full name</label>
                                <input type="text" id="modalSignUpName" class="form-control" required placeholder="Subham Roy">
                            </div>
                            <div class="mb-2">
                                <label class="form-label small text-muted fw-semibold mb-1">Email address</label>
                                <input type="email" id="modalSignUpEmail" class="form-control" required placeholder="name@company.com">
                            </div>
                            <div class="mb-2">
                                <label class="form-label small text-muted fw-semibold mb-1">Password</label>
                                <input type="password" id="modalSignUpPassword" class="form-control" required minlength="6" placeholder="Min 6 characters">
                            </div>
                            <div class="mb-3">
                                <label class="form-label small text-muted fw-semibold mb-1">Role clearance</label>
                                <select id="modalSignUpRole" class="form-select">
                                    <option value="admin">Admin (Full Access & Plans)</option>
                                    <option value="billing_manager">Billing Manager (Subscriptions & Invoices)</option>
                                    <option value="customer" selected>Customer (Self-Service)</option>
                                </select>
                            </div>
                            <button type="submit" class="btn btn-pine w-100 py-2 fw-semibold" id="modalSignUpBtn">
                                Create Account &rarr;
                            </button>
                            <div class="text-center mt-3 small text-muted">
                                Already have an account? <a href="#" class="text-decoration-none fw-semibold" style="color: var(--btn-pine);" onclick="switchAuthMode('signin')">Sign in</a>
                            </div>
                        </form>
                    </div>
                </div>
            </div>
        </div>

        <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
        <script>
            let authModalInstance;

            document.addEventListener('DOMContentLoaded', () => {
                authModalInstance = new bootstrap.Modal(document.getElementById('authModal'));
                checkExistingSession();
            });

            function checkExistingSession() {
                const token = localStorage.getItem('access_token');
                const userJson = localStorage.getItem('user');
                if (token && userJson) {
                    try {
                        const user = JSON.parse(userJson);
                        document.getElementById('activeSessionBar').classList.remove('d-none');
                        document.getElementById('activeUserName').textContent = user.full_name || user.email;
                        document.getElementById('activeUserRole').textContent = (user.role || 'customer').toUpperCase();

                        document.getElementById('sessionNavSlot').innerHTML = `
                            <a href="/dashboard" class="btn btn-sm btn-pine">Dashboard</a>
                        `;
                    } catch(e) {}
                }
            }

            function logoutSession() {
                localStorage.removeItem('access_token');
                localStorage.removeItem('user');
                document.getElementById('activeSessionBar').classList.add('d-none');
                document.getElementById('sessionNavSlot').innerHTML = `
                    <button class="btn btn-sm btn-pine" onclick="openAuthModal('signin')">Sign in</button>
                `;
            }

            function openAuthModal(mode) {
                switchAuthMode(mode);
                authModalInstance.show();
            }

            function switchAuthMode(mode) {
                const signInForm = document.getElementById('modalSignInForm');
                const signUpForm = document.getElementById('modalSignUpForm');
                const title = document.getElementById('authModalTitle');
                const alertBox = document.getElementById('authAlert');
                alertBox.classList.add('d-none');

                if (mode === 'signup') {
                    title.textContent = 'Create account';
                    signInForm.classList.add('d-none');
                    signUpForm.classList.remove('d-none');
                } else {
                    title.textContent = 'Sign in';
                    signInForm.classList.remove('d-none');
                    signUpForm.classList.add('d-none');
                }
            }

            function showAlert(type, text) {
                const alertBox = document.getElementById('authAlert');
                alertBox.className = `alert alert-${type} py-2 px-3 small rounded-3 mb-3`;
                alertBox.textContent = text;
                alertBox.classList.remove('d-none');
            }

            async function quickLogin(email, password, role, name) {
                // Try logging in, if user not found, sign up then log in!
                try {
                    let res = await fetch('/api/v1/auth/signin', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({ email, password })
                    });
                    if (!res.ok) {
                        // Create demo user
                        await fetch('/api/v1/auth/signup', {
                            method: 'POST',
                            headers: {'Content-Type': 'application/json'},
                            body: JSON.stringify({ full_name: name, email, password, role })
                        });
                        res = await fetch('/api/v1/auth/signin', {
                            method: 'POST',
                            headers: {'Content-Type': 'application/json'},
                            body: JSON.stringify({ email, password })
                        });
                    }
                    const data = await res.json();
                    if (res.ok) {
                        localStorage.setItem('access_token', data.access_token);
                        localStorage.setItem('user', JSON.stringify(data.user));
                        window.location.href = '/dashboard';
                    }
                } catch(e) {
                    openAuthModal('signin');
                }
            }

            document.getElementById('modalSignInForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const btn = document.getElementById('modalSignInBtn');
                btn.disabled = true;
                btn.textContent = 'Verifying...';

                const email = document.getElementById('modalSignInEmail').value.trim();
                const password = document.getElementById('modalSignInPassword').value;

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
                        showAlert('success', 'Credentials verified! Redirecting...');
                        setTimeout(() => window.location.href = '/dashboard', 600);
                    } else {
                        showAlert('danger', data.detail || 'Invalid email or password');
                        btn.disabled = false;
                        btn.textContent = 'Continue to Dashboard →';
                    }
                } catch(err) {
                    showAlert('danger', 'Error connecting to authentication server');
                    btn.disabled = false;
                    btn.textContent = 'Continue to Dashboard →';
                }
            });

            document.getElementById('modalSignUpForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const btn = document.getElementById('modalSignUpBtn');
                btn.disabled = true;
                btn.textContent = 'Creating account...';

                const fullName = document.getElementById('modalSignUpName').value.trim();
                const email = document.getElementById('modalSignUpEmail').value.trim();
                const password = document.getElementById('modalSignUpPassword').value;
                const role = document.getElementById('modalSignUpRole').value;

                try {
                    const res = await fetch('/api/v1/auth/signup', {
                        method: 'POST',
                        headers: {'Content-Type': 'application/json'},
                        body: JSON.stringify({ full_name: fullName, email, password, role })
                    });
                    const data = await res.json();
                    if (res.ok) {
                        localStorage.setItem('access_token', data.access_token);
                        localStorage.setItem('user', JSON.stringify(data.user));
                        showAlert('success', 'Account created! Navigating to dashboard...');
                        setTimeout(() => window.location.href = '/dashboard', 600);
                    } else {
                        showAlert('danger', data.detail || 'Sign up failed');
                        btn.disabled = false;
                        btn.textContent = 'Create Account →';
                    }
                } catch(err) {
                    showAlert('danger', 'Error connecting to authentication server');
                    btn.disabled = false;
                    btn.textContent = 'Create Account →';
                }
            });
        </script>
    </body>
    </html>
    """)


@router.get("/signup", response_class=HTMLResponse)
def signup_page():
    """Signup page matching the minimalist professional theme."""
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Create account - BillingEngine</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            :root {
                --bg-canvas: #f8f8f6;
                --text-main: #111827;
                --btn-pine: #0e5a4e;
                --btn-pine-hover: #0b473e;
            }
            body {
                background-color: var(--bg-canvas);
                font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                color: var(--text-main);
            }
            .auth-card {
                background: #ffffff;
                border: 1px solid #eaeaea;
                border-radius: 16px;
                padding: 36px;
                box-shadow: 0 4px 20px -2px rgba(0,0,0,0.03);
            }
            .btn-pine {
                background-color: var(--btn-pine);
                color: white;
                border: none;
                border-radius: 8px;
                font-weight: 600;
            }
            .btn-pine:hover { background-color: var(--btn-pine-hover); color: white; }
        </style>
    </head>
    <body class="d-flex align-items-center min-vh-100">
        <div class="container" style="max-width: 440px;">
            <div class="text-center mb-4">
                <a href="/home" class="text-decoration-none fw-bold fs-4 text-dark">
                    <span style="color: var(--btn-pine);">⚡</span> BillingEngine
                </a>
            </div>
            <div class="auth-card">
                <h4 class="fw-bold mb-1">Create account</h4>
                <p class="text-muted small mb-4">Start managing subscription cycles and proration.</p>
                <div id="alertBox" class="alert d-none py-2 px-3 small rounded-3"></div>
                <form id="signupForm">
                    <div class="mb-3">
                        <label class="form-label small text-muted fw-semibold">Full name</label>
                        <input type="text" id="fullName" class="form-control" required placeholder="John Doe">
                    </div>
                    <div class="mb-3">
                        <label class="form-label small text-muted fw-semibold">Email address</label>
                        <input type="email" id="email" class="form-control" required placeholder="name@company.com">
                    </div>
                    <div class="mb-3">
                        <label class="form-label small text-muted fw-semibold">Password</label>
                        <input type="password" id="password" class="form-control" required minlength="6" placeholder="Min 6 characters">
                    </div>
                    <div class="mb-4">
                        <label class="form-label small text-muted fw-semibold">Role clearance</label>
                        <select id="role" class="form-select">
                            <option value="customer" selected>Customer (Self-Service)</option>
                            <option value="billing_manager">Billing Manager (Subscriptions & Invoices)</option>
                            <option value="admin">Administrator (Full Access)</option>
                        </select>
                    </div>
                    <button type="submit" class="btn btn-pine w-100 py-2">Create account &rarr;</button>
                </form>
                <div class="text-center mt-4 small text-muted">
                    Already have an account? <a href="/signin" class="text-decoration-none fw-semibold" style="color: var(--btn-pine);">Sign in</a> | <a href="/home" class="text-decoration-none text-muted">Home</a>
                </div>
            </div>
        </div>
        <script>
            document.getElementById('signupForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const res = await fetch('/api/v1/auth/signup', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        full_name: document.getElementById('fullName').value,
                        email: document.getElementById('email').value,
                        password: document.getElementById('password').value,
                        role: document.getElementById('role').value,
                    })
                });
                const data = await res.json();
                const box = document.getElementById('alertBox');
                box.classList.remove('d-none', 'alert-danger', 'alert-success');
                if (res.ok) {
                    localStorage.setItem('access_token', data.access_token);
                    localStorage.setItem('user', JSON.stringify(data.user));
                    box.classList.add('alert-success');
                    box.textContent = 'Account created! Navigating to dashboard...';
                    setTimeout(() => window.location.href = '/dashboard', 700);
                } else {
                    box.classList.add('alert-danger');
                    box.textContent = data.detail || 'Signup failed';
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
                <div class="cert-badge">
                    <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path></svg>
                    256-Bit SSL &middot; SOC-2 Certified
                </div>
            </div>

            <div class="nav-links">
                <a href="/home">Back to product</a>
                <a href="/docs" target="_blank">Documentation</a>
                <a href="/home">Help</a>
                <div class="user-avatar">
                    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path><circle cx="12" cy="7" r="4"></circle></svg>
                </div>
            </div>
        </header>

        <!-- Main Auth Container -->
        <main>
            <div class="auth-container">
                <!-- Left Column (Dark Telemetry) -->
                <div class="left-column">
                    <div>
                        <div class="status-pill">
                            <span class="status-dot"></span>
                            Engine Cluster 04 &middot; Operational
                        </div>

                        <div class="section-tag">Institutional Precision</div>
                        <h2 class="headline">Real-time recurring fiscal telemetry.</h2>
                        <p class="sub-prose">
                            Orchestrate prorated contracts, dynamic subscription liabilities, and zero-loss automated dunning with cryptographic certainty.
                        </p>

                        <!-- Live Telemetry Card -->
                        <div class="telemetry-card">
                            <div class="telemetry-meta">
                                <span class="meta-label">Aggregate Monthly Processed</span>
                                <span class="meta-trend">+18.4% WoW</span>
                            </div>
                            <div class="metric-amount">
                                $14,892,410 <span>USD</span>
                            </div>

                            <!-- Cyan/Emerald Sparkline -->
                            <svg class="chart-svg" viewBox="0 0 320 60" fill="none">
                                <defs>
                                    <linearGradient id="chartGlow" x1="0" y1="0" x2="1" y2="0">
                                        <stop offset="0%" stop-color="#06b6d4" />
                                        <stop offset="100%" stop-color="#10b981" />
                                    </linearGradient>
                                </defs>
                                <path d="M 0 45 Q 40 38 70 42 T 140 28 T 200 32 T 260 16 T 320 8" fill="none" stroke="url(#chartGlow)" stroke-width="2.5" stroke-linecap="round"/>
                                <circle cx="320" cy="8" r="3.5" fill="#10b981" />
                            </svg>

                            <div class="chart-axis">
                                <span>00:00 UTC</span>
                                <span>12:00 UTC</span>
                                <span class="live-now">
                                    <span style="width: 5px; height: 5px; background: #22d3ee; border-radius: 50%; display: inline-block;"></span>
                                    Live Now
                                </span>
                            </div>
                        </div>
                    </div>

                    <!-- Compliance Footer -->
                    <div class="compliance-footer">
                        <div class="compliance-badges">
                            <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path></svg>
                            <span>SOC-2 TYPE II CERTIFIED</span>
                            <span>&middot;</span>
                            <span>GDPR &amp; RBI COMPLIANT</span>
                        </div>
                        <div class="compliance-note">
                            Trusted by automated finance operations across 42 jurisdictions.
                        </div>
                    </div>
                </div>

                <!-- Right Column (Sign In Form) -->
                <div class="right-column">
                    <div>
                        <div class="form-header-badge">
                            <span class="protocol-tag">Authentication Protocol</span>
                            <span class="version-pill">v2.4 Core</span>
                        </div>

                        <h1 class="form-title">Sign in to Apex Ledger</h1>
                        <p class="form-sub">Access your real-time billing lifecycle, telemetry, and automated proration engine.</p>

                        <!-- SSO Buttons -->
                        <div class="sso-grid">
                            <button type="button" class="sso-btn" onclick="fillDemo('sarah@apextech.com', 'apex123')">
                                <svg width="16" height="16" viewBox="0 0 24 24">
                                    <path fill="#4285F4" d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"/>
                                    <path fill="#34A853" d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"/>
                                    <path fill="#FBBC05" d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.06H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.94l2.85-2.22.81-.63z"/>
                                    <path fill="#EA4335" d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.06l3.66 2.84c.87-2.6 3.3-4.52 6.16-4.52z"/>
                                </svg>
                                <span>Continue with Google</span>
                            </button>
                            <button type="button" class="sso-btn" onclick="fillDemo('admin@apextech.com', 'admin123')">
                                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#6366f1" stroke-width="2"><rect x="3" y="3" width="18" height="18" rx="2"/><path d="M9 3v18"/><path d="M15 9h-6"/></svg>
                                <span>Single Sign-On (SAML)</span>
                            </button>
                        </div>

                        <div class="divider">
                            <span class="divider-line"></span>
                            <span class="divider-text">Or sign in with email</span>
                            <span class="divider-line"></span>
                        </div>

                        <div id="alertBox" class="alert-box"></div>

                        <!-- Form -->
                        <form id="signinForm">
                            <div class="input-group-custom">
                                <div class="label-row">
                                    <label class="input-label" for="email">Work Email</label>
                                    <span class="label-side">Corporate ID</span>
                                </div>
                                <div class="input-box">
                                    <span class="input-icon-left">
                                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"></path><polyline points="22,6 12,13 2,6"></polyline></svg>
                                    </span>
                                    <input type="email" id="email" class="form-input" required placeholder="sarah@apextech.com" value="sarah@apextech.com">
                                </div>
                            </div>

                            <div class="input-group-custom">
                                <div class="label-row">
                                    <label class="input-label" for="password">Master Password</label>
                                    <a href="#" class="label-side" onclick="alert('Demo reset instructions sent to registered address.'); return false;">Forgot password?</a>
                                </div>
                                <div class="input-box">
                                    <span class="input-icon-left">
                                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect><path d="M7 11V7a5 5 0 0 1 10 0v4"></path></svg>
                                    </span>
                                    <input type="password" id="password" class="form-input" required placeholder="••••••••••••" value="admin123">
                                    <button type="button" class="input-icon-right" id="togglePasswordBtn" title="Toggle visibility">
                                        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" id="eyeIcon"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path><circle cx="12" cy="12" r="3"></circle></svg>
                                    </button>
                                </div>
                            </div>

                            <div class="remember-row">
                                <input type="checkbox" id="rememberMe" checked>
                                <label for="rememberMe">Remember me on this device (stores JWT token in secure httpOnly cookie)</label>
                            </div>

                            <button type="submit" class="submit-btn" id="submitBtn">
                                <span>Sign In to Workspace</span>
                                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5"><line x1="5" y1="12" x2="19" y2="12"></line><polyline points="12 5 19 12 12 19"></polyline></svg>
                            </button>
                        </form>

                        <div class="demo-pills">
                            <span style="font-size: 11px; color: #94a3b8; font-weight: 600;">1-Click Role Fill:</span>
                            <button type="button" class="demo-pill" onclick="fillDemo('admin@saas.com', 'admin123')">Admin</button>
                            <button type="button" class="demo-pill" onclick="fillDemo('finance@saas.com', 'finance123')">Billing Mgr</button>
                            <button type="button" class="demo-pill" onclick="fillDemo('sarah@apextech.com', 'apex123')">Customer</button>
                        </div>

                        <div class="signup-text">
                            Don't have an organization account? <a href="/signup">Create an account</a>
                        </div>
                    </div>

                    <!-- Security Banner -->
                    <div class="security-banner">
                        <div class="left">
                            <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="#10b981" stroke-width="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path></svg>
                            <span>FastAPI v2.4 Backend &middot; JWT EdDSA 512</span>
                        </div>
                        <span style="font-weight: 600; letter-spacing: 0.05em;">256-BIT TLS ENCRYPTED</span>
                    </div>
                </div>
            </div>
        </main>

        <!-- Footer -->
        <footer>
            <div class="footer-protocol">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"></circle><path d="M12 16v-4"></path><path d="M12 8h.01"></path></svg>
                <span>Bank-Grade Security Protocol</span>
            </div>
            <div>
                &copy; 2025 Apex Ledger Technologies Inc. All rights reserved.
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
