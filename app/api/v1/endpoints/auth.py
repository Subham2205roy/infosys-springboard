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
# REST Auth Endpoints (JWT)
# -------------------------------------------------------------
@router.post("/auth/signup", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def signup(user_in: UserCreate, db: Session = Depends(get_db)):
    """Register a new user account and return JWT access token."""
    existing = db.query(User).filter(User.email == user_in.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="User with this email already exists")

    user = User(
        email=user_in.email,
        full_name=user_in.full_name,
        hashed_password=hash_password(user_in.password),
        is_active=True,
    )
    db.add(user)
    db.commit()
    db.refresh(user)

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


# -------------------------------------------------------------
# Interactive Frontend HTML Pages: Home, Signup, Signin
# -------------------------------------------------------------
@router.get("/home", response_class=HTMLResponse)
def home_page():
    """Application Home page with interactive subscription dashboard & navigation."""
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>SaaS Billing & Subscriptions - Home</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body { background: #f8fafc; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; }
            .hero { padding: 60px 0; background: linear-gradient(135deg, #1e293b, #0f172a); color: white; border-radius: 0 0 24px 24px; }
            .card-hover:hover { transform: translateY(-3px); box-shadow: 0 10px 25px -5px rgba(0,0,0,0.1); transition: all 0.2s; }
        </style>
    </head>
    <body>
        <nav class="navbar navbar-expand-lg navbar-dark bg-dark px-4">
            <a class="navbar-brand fw-bold" href="/home">🚀 Billing Engine</a>
            <div class="ms-auto" id="nav-actions">
                <a href="/signin" class="btn btn-outline-light btn-sm me-2">Sign In</a>
                <a href="/signup" class="btn btn-primary btn-sm me-2">Sign Up</a>
                <a href="/ui/invoices" class="btn btn-warning btn-sm">Invoices UI</a>
            </div>
        </nav>
        
        <header class="hero text-center mb-5">
            <div class="container">
                <h1 class="display-5 fw-bold">SaaS Billing & Subscription Management</h1>
                <p class="lead text-light opacity-75">Subscription Lifecycle Engine, Proration, Invoice Generation & Payment Webhooks</p>
                <div class="mt-4">
                    <a href="/docs" class="btn btn-light btn-lg px-4 me-2 fw-semibold">Interactive Swagger Docs</a>
                    <a href="/ui/invoices" class="btn btn-primary btn-lg px-4 fw-semibold">Manage Invoices</a>
                </div>
            </div>
        </header>

        <main class="container">
            <div class="row g-4">
                <div class="col-md-4">
                    <div class="card card-hover p-4 border-0 shadow-sm rounded-4 h-100">
                        <h4 class="fw-bold text-primary">📦 Plans & Subscriptions</h4>
                        <p class="text-muted">Create, update, archive pricing plans. Manage active, trial, paused and cancelled customer subscriptions.</p>
                        <a href="/docs#/Plans" class="mt-auto text-decoration-none fw-semibold">Explore APIs &rarr;</a>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card card-hover p-4 border-0 shadow-sm rounded-4 h-100">
                        <h4 class="fw-bold text-success">⚖️ Proration & Billing</h4>
                        <p class="text-muted">Dynamic mid-cycle upgrade credit calculations, automated hourly renewal cycles, and cancellation refunds.</p>
                        <a href="/docs#/Customers%20%26%20Subscriptions" class="mt-auto text-decoration-none fw-semibold">Explore APIs &rarr;</a>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card card-hover p-4 border-0 shadow-sm rounded-4 h-100">
                        <h4 class="fw-bold text-danger">💳 Webhooks & PDF Invoices</h4>
                        <p class="text-muted">Mock payment gateway processing, automated status updates, instant PDF invoice generation & downloads.</p>
                        <a href="/ui/invoices" class="mt-auto text-decoration-none fw-semibold">View Invoices &rarr;</a>
                    </div>
                </div>
            </div>
        </main>
    </body>
    </html>
    """)


@router.get("/signup", response_class=HTMLResponse)
def signup_page():
    """Signup page for user registration."""
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Sign Up - Billing Engine</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body class="bg-light d-flex align-items-center min-vh-100">
        <div class="container" style="max-width: 420px;">
            <div class="card border-0 shadow-sm rounded-4 p-4">
                <h3 class="fw-bold text-center mb-1">Create Account</h3>
                <p class="text-muted text-center mb-4">FastAPI JWT Authentication</p>
                <div id="alertBox" class="alert d-none"></div>
                <form id="signupForm">
                    <div class="mb-3">
                        <label class="form-label">Full Name</label>
                        <input type="text" id="fullName" class="form-control" required placeholder="John Doe">
                    </div>
                    <div class="mb-3">
                        <label class="form-label">Email Address</label>
                        <input type="email" id="email" class="form-control" required placeholder="name@example.com">
                    </div>
                    <div class="mb-3">
                        <label class="form-label">Password</label>
                        <input type="password" id="password" class="form-control" required minlength="6" placeholder="••••••••">
                    </div>
                    <button type="submit" class="btn btn-primary w-100 py-2 fw-semibold">Sign Up</button>
                </form>
                <div class="text-center mt-3">
                    <small>Already have an account? <a href="/signin">Sign In</a></small>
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
                    })
                });
                const data = await res.json();
                const box = document.getElementById('alertBox');
                box.classList.remove('d-none', 'alert-danger', 'alert-success');
                if (res.ok) {
                    localStorage.setItem('access_token', data.access_token);
                    box.classList.add('alert-success');
                    box.textContent = 'Account created successfully! Redirecting...';
                    setTimeout(() => window.location.href = '/home', 1200);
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
def signin_page():
    """Signin page for JWT authentication."""
    return HTMLResponse(content="""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Sign In - Billing Engine</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    </head>
    <body class="bg-light d-flex align-items-center min-vh-100">
        <div class="container" style="max-width: 400px;">
            <div class="card border-0 shadow-sm rounded-4 p-4">
                <h3 class="fw-bold text-center mb-1">Sign In</h3>
                <p class="text-muted text-center mb-4">Access your billing dashboard</p>
                <div id="alertBox" class="alert d-none"></div>
                <form id="signinForm">
                    <div class="mb-3">
                        <label class="form-label">Email Address</label>
                        <input type="email" id="email" class="form-control" required placeholder="name@example.com">
                    </div>
                    <div class="mb-3">
                        <label class="form-label">Password</label>
                        <input type="password" id="password" class="form-control" required placeholder="••••••••">
                    </div>
                    <button type="submit" class="btn btn-primary w-100 py-2 fw-semibold">Sign In</button>
                </form>
                <div class="text-center mt-3">
                    <small>Don't have an account? <a href="/signup">Sign Up</a></small>
                </div>
            </div>
        </div>
        <script>
            document.getElementById('signinForm').addEventListener('submit', async (e) => {
                e.preventDefault();
                const res = await fetch('/api/v1/auth/signin', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        email: document.getElementById('email').value,
                        password: document.getElementById('password').value,
                    })
                });
                const data = await res.json();
                const box = document.getElementById('alertBox');
                box.classList.remove('d-none', 'alert-danger', 'alert-success');
                if (res.ok) {
                    localStorage.setItem('access_token', data.access_token);
                    box.classList.add('alert-success');
                    box.textContent = 'Login successful! Redirecting...';
                    setTimeout(() => window.location.href = '/home', 1000);
                } else {
                    box.classList.add('alert-danger');
                    box.textContent = data.detail || 'Invalid credentials';
                }
            });
        </script>
    </body>
    </html>
    """)
