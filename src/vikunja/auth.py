from httpx import Response

from models.user import UserRegister, User, UserLogin, Token, ApiTokenCreate, ApiToken
from models.web import HTTPError
from vikunja.vikunja_client import handle_response


async def register(client, user_register: UserRegister) -> User | HTTPError:
    user_register_json = user_register.model_dump()
    r: Response = await client.post("/register", json=user_register_json)
    user = handle_response(r, User)
    return user

async def login(client, credentials: UserLogin) -> Token | HTTPError:
    user_user_login = credentials.model_dump()
    r: Response = await client.post("/login", json=user_user_login)
    jwt = handle_response(r, Token)
    return jwt

async def create_api_token(client, token_register: ApiTokenCreate, jwt: Token) -> ApiToken | HTTPError:
    token_register_json = token_register.model_dump()
    r: Response = await client.post("/tokens", json=token_register_json)
    api_token = handle_response(r, ApiToken)
    return api_token
