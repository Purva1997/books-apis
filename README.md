# Book Management API with Admin Authentication

A secure FastAPI application for managing books with JWT-based admin authentication and PostgreSQL database integration.

## Features

- **Secure Admin Authentication** - JWT token-based authentication
- **Complete Book Management** - CRUD operations for books
- **PostgreSQL Database** - Persistent data storage
- **Environment Configuration** - Configurable via `.env` file
- **Interactive API Documentation** - Swagger UI included
- **Password Security** - Bcrypt password hashing

## Quick Start Guide

### 1. Install Dependencies

```bash
pip install fastapi uvicorn sqlalchemy psycopg2-binary python-jose[cryptography] passlib[bcrypt] python-dotenv
```

### 2. Set Up Environment Variables

Create a `.env` file in your project root:

```env
SECRET_KEY=your-secret-key-here-make-it-long-and-secure
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DATABASE_URL=postgresql://username:password@localhost/dbname
API_URL=http://localhost:8000
```

### 3. Database Setup

```bash
# Create database tables
python3 create_db.py
```

### 4. Create Admin User (Important Pre-Step!)

**Before you can login, you need to create an admin user in the database:**

1. **Run the server** to generate password hash:

   ```bash
   uvicorn main:app --reload
   ```

2. **When prompted**, enter your desired admin password in the terminal:

   ```
   Enter password to hash: your_admin_password
   ```

3. **Copy the generated hash** from the terminal output:

   ```
   ✅hashed_password: $2b$12$...
   ```

4. **Manually insert admin user** into your database:

   ```sql
   INSERT INTO admin (username, hashed_password, disabled)
   VALUES ('admin', '$2b$12$YOUR_GENERATED_HASH_HERE', false);
   ```

### 5. Start the Server

```bash
uvicorn main:app --reload
```

### 6. Access the API

- **API Documentation**: http://127.0.0.1:8000/docs

## Admin Login

**Use the admin credentials you created in Step 4:**

- **Username**: `admin` (or whatever username you chose)
- **Password**: The password you entered when generating the hash

### How to Login:

1. Go http://127.0.0.1:8000/docs
2. Click the "Authorize" button
3. Enter your admin username and password
4. Click "Authorize"
5. Now you can use all protected endpoints!

## API Endpoints

### Authentication

| Method | Endpoint | Description      | Auth Required |
| ------ | -------- | ---------------- | ------------- |
| POST   | `/token` | Get access token | No            |

### Book Management

| Method | Endpoint                | Description   | Auth Required |
| ------ | ----------------------- | ------------- | ------------- |
| GET    | `/getallbooksdetails`   | Get all books | Yes           |
| POST   | `/addbook`              | Add new book  | Yes           |
| PUT    | `/updatebook/{book_id}` | Update book   | Yes           |
| DELETE | `/deletebook/{book_id}` | Delete book   | Yes           |

## Book Data Format

When adding or updating a book, use this format:

```json
{
  "name": "The Great Gatsby",
  "author": "F. Scott Fitzgerald",
  "price": 15
}
```

## Database Tables

### Admin Table

- `id` - Auto-generated ID
- `username` - Admin username
- `hashed_password` - Encrypted password
- `disabled` - Account status

### Book Table

- `id` - Auto-generated ID
- `name` - Book title
- `author` - Book author
- `price` - Book price

## 📁 Project Files

- `main.py` - Main FastAPI application
- `models.py` - Database models (Admin, Book)
- `database.py` - Database connection setup
- `create_db.py` - Script to create database tables
- `.env` - Environment variables (create this file)
