from typing import Dict, Optional
from pydantic import BaseModel, Field
from fastapi import FastAPI, Path, Query

app = FastAPI()


@app.get("/hello/{who}")
async def sey_hello(
        who: int = Path(
            ...,
            title='Id of the user to whom to send the message.',
            ge=0,
            le=4,
        ),
        message: Optional[str]=Query(
            None,
            title="Say something pleasant to the user. Don't be arrogant (do not use uppercase)",
            regex='^[a-z0-9_\-]+$'
        )
):
    fake_user_db = {1: "admin", 2: "Vlad"}
    user = fake_user_db.get(who, "username")
    return {"message": f"{message}, {user}"}



class Author(BaseModel):
    name: str
    born_year: int = Field(..., lt = 500)

class Book(BaseModel):
    title: str
    author: Author
    text: Optional[str] = None


@app.post('/books')
@app.post('/books/{idx}')
async def post_book(
        book: Book,
        idx: Optional[str] =None
):
    return {
        'message': f"{book.author.name} wrote a great book!"
        + f" I definitely will read {book.title}!"
    }