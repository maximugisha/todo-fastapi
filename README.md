# Modular Todo API (FastAPI + SQLite + JWT)

This repository contains a modular Todo backend built with FastAPI, SQLAlchemy (SQLite), and JWT authentication. It includes:
- Auth module: signup, login (form and JSON), profile, admin flag.
- Todos module: lists and items CRUD, archiving, completion.
- Calendar module: pluggable calendar service with a Google placeholder.
- Admin module: protected endpoints for managing users, lists, and items.

This README is tailored to help a .NET frontend team integrate with the API.

## Quick start

- Python 3.10+
- Create/activate a virtual environment, then:
  pip install -r requirements.txt
  uvicorn main:app --reload

API will be available at: http://127.0.0.1:8000
Open interactive docs at: http://127.0.0.1:8000/docs

Environment variables (optional):
- DATABASE_URL (default: sqlite:///./todo.db)
- JWT_SECRET (default: dev-secret-change-me)
- JWT_EXPIRE_MINUTES (default: 60)

SQLite schema is auto-created at startup. A lightweight migration adds users.is_admin if missing.

## Authentication

- JWT Bearer tokens. Include in Authorization header: "Bearer {token}".
- Two login options to support different clients:
  1) Form login (OAuth2PasswordRequestForm compatible)
     POST /auth/v1/login
     Content-Type: application/x-www-form-urlencoded
     body: username={email}&password={password}
  2) JSON login (recommended for most frontends)
     POST /auth/login
     Content-Type: application/json
     body: { "email": "user@example.com", "password": "secret" }

- Signup returns both token and user details:
  POST /auth/signup
  { "email", "password", "full_name"? }
  Response: { access_token, token_type, user }

- Get current user profile:
  GET /auth/me (requires Authorization Bearer token)

User model (response fields):
- id: int
- email: string
- full_name: string|null
- is_admin: bool

## Endpoints summary (for .NET integration)

Base URL: http://127.0.0.1:8000
All protected routes require Authorization: Bearer {token}

Auth
- POST /auth/signup -> returns { access_token, token_type, user }
- POST /auth/v1/login (form) -> { access_token, token_type }
- POST /auth/login (json) -> { access_token, token_type, user }
- GET  /auth/me -> UserOut

Todo Lists
- POST /todos/lists { name } -> TodoListOut
- GET  /todos/lists -> List<TodoListOut> (non-archived for the current user)
- PATCH /todos/lists/{list_id} { name? } -> TodoListOut
- DELETE /todos/lists/{list_id} -> 204 No Content
- POST /todos/lists/{list_id}/archive -> TodoListOut
- POST /todos/lists/{list_id}/unarchive -> TodoListOut

Todo Items
- POST /todos/lists/{list_id}/items { title, description?, due_at? } -> TodoItemOut
- GET  /todos/lists/{list_id}/items -> List<TodoItemOut>
- PATCH /todos/items/{item_id} { title?, description?, due_at?, completed? } -> TodoItemOut
- DELETE /todos/items/{item_id} -> 204 No Content
- POST /todos/items/{item_id}/complete -> TodoItemOut

Calendar (placeholder)
- POST /calendar/add-event?title=...&start=ISO&end=ISO? -> { user_id, result }
  Note: start/end can be sent as ISO-8601 query params. If end is omitted but start is provided, 1 hour duration is assumed.

Admin (requires user.is_admin = true)
- GET  /admin/users -> List<{ id, email, full_name, is_active, is_admin }>
- POST /admin/users/{user_id}/deactivate -> { status: "ok" }
- GET  /admin/lists -> List<{ id, name, archived, owner_id }>
- GET  /admin/items -> List<{ id, title, completed, list_id }>

How to assign admin:
- There is no public API to promote a user in this demo. Set users.is_admin = 1 in the database, or seed your first user as admin manually. Example with SQLite CLI:
  sqlite3 todo.db
  UPDATE users SET is_admin = 1 WHERE email = 'user@example.com';

## Data contracts

TodoListOut
- id: int
- name: string
- archived: bool
- items: TodoItemOut[]

TodoItemOut
- id: int
- title: string
- description: string|null
- due_at: string (ISO-8601) | null
- completed: bool

## .NET frontend integration tips

- Use HttpClient with a DelegatingHandler to inject the Bearer token once obtained from signup/login.
- Deserialize responses using System.Text.Json with PropertyNameCaseInsensitive = true (FastAPI returns camelCase-like JSON keys that match property names here). All keys are lower_snake_case; you may add [JsonPropertyName] attributes in C# models as needed.
- Date-times are ISO-8601 (UTC). Ensure DateTime or DateTimeOffset is used appropriately.
- Persist token securely (e.g., ProtectedLocalStorage in Blazor, or secure storage on desktop/mobile).
- Handle 401 by redirecting to login and clearing token.
- For form login against /auth/v1/login, send application/x-www-form-urlencoded. Prefer JSON login /auth/login to keep payloads consistent in .NET.

Suggested C# DTOs:

class AuthResponse { public string access_token {get;set;} public string token_type {get;set;} public UserOut user {get;set;} }
class Token { public string access_token {get;set;} public string token_type {get;set;} }
class UserOut { public int id {get;set;} public string email {get;set;} public string full_name {get;set;} public bool is_admin {get;set;} }
class TodoListCreate { public string name {get;set;} }
class TodoListUpdate { public string name {get;set;} }
class TodoItemCreate { public string title {get;set;} public string description {get;set;} public DateTime? due_at {get;set;} }
class TodoItemUpdate { public string title {get;set;} public string description {get;set;} public DateTime? due_at {get;set;} public bool? completed {get;set;} }
class TodoItemOut { public int id {get;set;} public string title {get;set;} public string description {get;set;} public DateTime? due_at {get;set;} public bool completed {get;set;} }
class TodoListOut { public int id {get;set;} public string name {get;set;} public bool archived {get;set;} public List<TodoItemOut> items {get;set;} }

## Testing with the bundled HTTP file

Use test_main.http (JetBrains HTTP Client compatible). Update http-client.env.json variables token, list_id, item_id as you go.

## CORS

CORS is open to all origins by default to simplify frontend dev. Adjust in main.py for production.

## Roadmap

- Replace placeholder Google Calendar with real implementation + OAuth consent.
- Add user management endpoints to grant/revoke admin in-app.
- Add pagination and search.
- Add Alembic migrations for production use.
