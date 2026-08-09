from pydantic import BaseModel
from uuid import UUID

class UserCreate(BaseModel):
    email : str
    password : str
    name : str

class Token(BaseModel):
    access_token : str
    token_type : str

class TokenData(BaseModel):
    user_id : UUID