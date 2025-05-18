from pydantic import BaseModel

class PostCreate(BaseModel):
    title: str
    content: str

class PostOut(PostCreate):
    id: int
    class Config:
        orm_mode = True

class UserCreate(BaseModel):
    username: str

class UserOut(BaseModel):
    id: int
    username: str
    class Config:
        orm_mode = True
