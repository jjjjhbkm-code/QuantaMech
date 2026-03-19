from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded
from app.core.config import settings
from app.api.routes import (cad, surrogate, pinn, generative, fmea, pipeline, auth, cost, fatigue, time_estimator , vibration , weld)

# ── Rate Limiter ──────────────────────────────────────────────
limiter = Limiter(key_func=get_remote_address)

app = FastAPI(
    title       = settings.APP_NAME,
    version     = settings.APP_VERSION,
    description = "AI-Powered Mechanical Engineering Platform",
    docs_url    = "/docs",
    redoc_url   = "/redoc"
)

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins     = ["*"],
    allow_credentials = True,
    allow_methods     = ["*"],
    allow_headers     = ["*"],
)

@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"]        = "DENY"
    response.headers["X-XSS-Protection"]       = "1; mode=block"
    return response

@app.on_event("startup")
async def startup():
    from app.core.database import create_tables
    create_tables()
    print("✅ QuantaMech started with security features!")

# ── Routes ────────────────────────────────────────────────────
app.include_router(cad.router,        prefix="/api/v1/cad",        tags=["CAD Parser"])
app.include_router(surrogate.router,  prefix="/api/v1/surrogate",  tags=["Surrogate Model"])
app.include_router(pinn.router,       prefix="/api/v1/pinn",       tags=["PINN Solver"])
app.include_router(generative.router, prefix="/api/v1/generative", tags=["Generative Design"])
app.include_router(fmea.router,       prefix="/api/v1/fmea",       tags=["FMEA Engine"])
app.include_router(pipeline.router,   prefix="/api/v1/pipeline",   tags=["Master Pipeline"])
app.include_router(auth.router,       prefix="/api/v1/auth",       tags=["Authentication"])
app.include_router(cost.router,       prefix="/api/v1/cost",       tags=["Cost Estimation"])
app.include_router(fatigue.router, prefix="/api/v1/fatigue", tags=["Fatigue Life"])
app.include_router(
    time_estimator.router,
    prefix = "/api/v1/time",
    tags   = ["Manufacturing Time"]
)

app.include_router(
    vibration.router,
    prefix = "/api/v1/vibration",
    tags   = ["Vibration Analysis"]
)

app.include_router(
    weld.router,
    prefix = "/api/v1/weld",
    tags   = ["Weld Analysis"]
)

@app.get("/", tags=["Health"])
@limiter.limit("30/minute")
async def root(request: Request):
    return {
        "app":     settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status":  "running",
        "modules": [
            "cad", "surrogate", "pinn",
            "generative", "fmea", "pipeline",
            "auth", "cost", "fatigue" , "time" , "vibration"
        ]
    }

@app.get("/health", tags=["Health"])
@limiter.limit("30/minute")
async def health(request: Request):
    return {"status": "healthy"}