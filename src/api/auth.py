from models.user import UserRegister, UserLogin, ApiTokenCreate, ApiToken
from vikunja.auth import register, login, create_api_token
from vikunja.vikunja_client import vikunja_client
from fastapi import FastAPI

api_app = FastAPI()

@api_app.post("/auth/register")
async def get_new_user_token(user_register: UserRegister, token_register: ApiTokenCreate) -> ApiToken:
    async with vikunja_client() as client:
        await register(client=client, user_register=user_register)
        user_credentials = UserLogin(username=user_register.username, password=user_register.password)
        jwt = await login(client=client, credentials=user_credentials)
        api_token = await create_api_token(client=client, token_register=token_register, jwt=jwt)
    return api_token

