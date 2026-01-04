from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from app.api.deps import get_auth_service, get_user_service
from app.schemas.token import Token
from app.schemas.user import UserCreate, UserRead
from app.services.auth_service import AuthService
from app.services.user_service import UserService

router = APIRouter()

@router.post("/login", response_model=Token)
async def login_access_token(
    form_data: OAuth2PasswordRequestForm = Depends(),
    service: AuthService = Depends(get_auth_service)
):
    return await service.login(form_data.username, form_data.password)

@router.post("/register", response_model=UserRead)
async def register_user(
    user_in: UserCreate, 
    service: UserService = Depends(get_user_service)
):
    return await service.create_user(user_in)