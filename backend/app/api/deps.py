from app.core.security import verify_api_key
from fastapi import Depends

# Reusable dependency — add to any route that needs auth
AuthDep = Depends(verify_api_key)