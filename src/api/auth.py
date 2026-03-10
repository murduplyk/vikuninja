from fastapi import FastAPI, HTTPException

from models.user import UserRegister, UserLogin, ApiTokenCreate, ApiToken
from models.web import HTTPError
from vikunja.auth import register, login, create_api_token
from vikunja.vikunja_client import vikunja_client

api_app = FastAPI()

@api_app.post("/auth/register")
async def create_new_user_token(user_register: UserRegister, token_register: ApiTokenCreate) -> ApiToken:
    async with vikunja_client() as client:
        registration_response = await register(client=client, user_register=user_register)
        if isinstance(registration_response, HTTPError):
            raise HTTPException(status_code=registration_response.code, detail=registration_response.message)
        user_credentials = UserLogin(username=user_register.username, password=user_register.password)
        jwt = await login(client=client, credentials=user_credentials)
    async with vikunja_client(jwt.token) as client:
        api_token = await create_api_token(client=client, token_register=token_register)
    return api_token

