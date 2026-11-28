import secrets
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from backend.config import ADMIN_USERNAME, ADMIN_PASSWORD

security = HTTPBasic()

def verify_admin(
    credentials: HTTPBasicCredentials = Depends(security)
):
    if not ADMIN_PASSWORD:
        raise HTTPException(
            status_code=503,
            detail="Admin credentials are not configured."
        )

    username_ok = secrets.compare_digest(
        credentials.username,
        ADMIN_USERNAME
    )

    password_ok = secrets.compare_digest(
        credentials.password,
        ADMIN_PASSWORD
    )

    if not (username_ok and password_ok):
        raise HTTPException(
            status_code=401,
            detail="Invalid admin credentials."
        )

    return credentials.username
