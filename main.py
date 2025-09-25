import os
from fastapi import FastAPI,status,HTTPException,Depends
from pydantic import BaseModel
import models
import getpass
from database import sessionLocal
from fastapi.security import OAuth2PasswordBearer,OAuth2PasswordRequestForm,HTTPBearer
from datetime import timedelta, datetime
from jose import JWTError, jwt
from passlib.context import CryptContext
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


# Get configuration from environment variables
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES"))
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./test.db")
API_URL = os.getenv("API_URL", "http://localhost:8000")

# # Print environment variables status
print("🔧 Environment Variables Status:")
print(f"SECRET_KEY: {'✅ Loaded' if os.getenv('SECRET_KEY') else '⚠️ Using default'}")
print(f"ALGORITHM: {'✅ Loaded' if os.getenv('ALGORITHM') else '⚠️ Using default'}")
print(f"ACCESS_TOKEN_EXPIRE_MINUTES: {'✅ Loaded' if os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES') else '⚠️ Using default'}")
print(f"DATABASE_URL: {'✅ Loaded' if os.getenv('DATABASE_URL') else '⚠️ Using default'}")
print(f"API_URL: {'✅ Loaded' if os.getenv('API_URL') else '⚠️ Using default'}")
print(f"Current API URL: {API_URL}")
print("-" * 50)




class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    username: str | None = None

class User(BaseModel):
    username: str
    email: str | None = None
    full_name: str | None = None
    disabled: bool | None = None

class UserInDB(User):
    hashed_password: str

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
password = getpass.getpass("Enter password to hash: ")
hashed_password = pwd_context.hash(password)
print(f"✅hashed_password: {hashed_password}")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl = "token")

app = FastAPI()


def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def get_password_hash(password):
    return pwd_context.hash(password)

def get_user(db, username: str):
    if username in db:
        user_data = db[username]
        return UserInDB(**user_data)
    
    return None
    
def authenticate_user(username: str, password: str):
    db = sessionLocal()
    user = db.query(models.Admin).filter(models.Admin.username == username).first()
    db.close()
    if not user:
        return False
    if not verify_password(password, user.hashed_password):
        return False
    return user

def create_access_token(data: dict, expires_delta: timedelta | None = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)

    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme)):
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Not valid credentials",
        headers={"WWW-Authenticate": "Bearer"}
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
            
        token_data = TokenData(username=username)
    except JWTError:
        raise credentials_exception
    db = sessionLocal()
    user = db.query(models.Admin).filter(models.Admin.username == token_data.username).first()
    db.close()
    if user is None:
        raise credentials_exception
    return user


async def get_current_active_user(current_user: UserInDB = Depends(get_current_user)):
    if current_user.disabled:
        raise HTTPException(status_code=400, detail="Inactive user")
    return current_user



@app.post("/token", response_model=Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    print(f"form_data.username: {form_data.username}")
    print(f"form_data.password: {form_data.password}")
    print(f"user: {user}")
    if not user:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"}
        )
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(data={"sub": user.username}, expires_delta=access_token_expires)
    return {"access_token": access_token, "token_type": "bearer"}

def read_protected(current_user: models.Admin = Depends(get_current_user)):
    return {"message": f"Hello {current_user.username}, you are authenticated!"}

    
class OurDataBase(BaseModel):
    class Config:
        orm_mode = True

class Book(OurDataBase):
    id: int
    name: str
    author: str
    price: int


@app.get('/getallbooksdetails', response_model = list[Book], status_code=200)
def get_all_books_details(current_user: models.Admin = Depends(get_current_user)):
    db_session = sessionLocal()
    books = db_session.query(models.Book).all()
    db_session.close()
    return books


@app.post('/addbook',response_model = Book, status_code=201)
def add_book(book: Book, current_user:models.Admin = Depends(get_current_user)):
    db_session = sessionLocal()
    new_book = models.Book(name=book.name, author=book.author, price=book.price)
    db_session.add(new_book)
    db_session.commit()
    db_session.refresh(new_book)
    db_session.close()
    return new_book

@app.put('/updatebook/{book_id}',response_model = Book,status_code=200)
def update_book(book_id: int, book: Book, current_user:models.Admin = Depends(get_current_user)):
    db_session = sessionLocal()
    find_book = db_session.query(models.Book).filter(models.Book.id == book_id).first()
    
    if find_book is None:
        db_session.close()
        raise HTTPException(status_code=404, detail="Book not found")
    
    find_book.name = book.name
    find_book.author = book.author
    find_book.price = book.price
    db_session.commit()
    db_session.refresh(find_book)
    db_session.close()
    return find_book

@app.delete('/deletebook/{book_id}',response_model = Book,status_code=200)
def delete_book(book_id: int, current_user:models.Admin = Depends(get_current_user)):
    db_session = sessionLocal()
    find_book = db_session.query(models.Book).filter(models.Book.id == book_id).first()
    
    if find_book is None:
        db_session.close()
        raise HTTPException(status_code=404, detail="Book not found")
    
    db_session.delete(find_book)
    db_session.commit()
    db_session.close()
    return find_book