# ЛР №3 — серверна частина та REST API

## Запуск на Windows (PowerShell)
Потрібен Python 3.11 або новіший, Git. Команди з кореня репозиторію:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
$env:ADMIN_EMAIL="admin@example.com"
$env:ADMIN_PASSWORD=Read-Host "Введіть локальний тестовий пароль (8+ символів)"
.\.venv\Scripts\python.exe -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Swagger: http://127.0.0.1:8000/docs ; OpenAPI JSON: http://127.0.0.1:8000/openapi.json. Для захищених маршрутів виконайте POST /api/auth/login, скопіюйте access_token в Authorize (без префікса Bearer). Не публікуйте токени або паролі. Адміністратор створюється при першому запуску, якщо задано змінні середовища. Зміна пароля через змінну не змінює вже створений обліковий запис.

За замовчуванням SQLite. Для цільового PostgreSQL: задати POSTGRES_PASSWORD, виконати docker compose up -d db, встановити DATABASE_URL у форматі postgresql+psycopg://assets:<URL-encoded-password>@127.0.0.1:5432/assets перед запуском API. PostgreSQL у середовищі перевірки не запущено.

## Структура
- backend/db.py — ORM, 6 сутностей, сесія, FK та унікальний індекс.
- backend/schemas.py — Pydantic DTO.
- backend/services.py — правила обліку, конфлікти, CRUD.
- backend/main.py — маршрути FastAPI, DI через Depends, OpenAPI.
- backend/auth.py — підготовлена залежність JWT/RBAC для інтеграції; окремий звіт безпеки в ЛР №4.

## Тест
`python -m pytest -q -s tests/test_lab3.py` (окремий процес).
Фактично виконано на SQLite: один інтеграційний тест, 13 надрукованих HTTP-перевірок та успішний логін. 1 passed.

| Метод і маршрут | Код |
|---|---:|
| GET /openapi.json | 200 |
| GET /api/categories | 200 |
| POST /api/assets | 201 |
| GET /api/assets/1 | 200 |
| GET /api/assets?q=LAB3-001 | 200 |
| GET /api/assets?status=working | 200 |
| PUT /api/assets/1 | 200 |
| POST /api/assets (дубль) | 409 |
| POST /api/assets (порожнє ім'я) | 422 |
| POST /api/assets (некоректний статус) | 422 |
| POST /api/assets (відсутня категорія) | 404 |
| DELETE /api/assets/1 | 204 |
| GET /api/assets/1 після видалення | 404 |

Swagger UI оголошено FastAPI; JSON-схему перевірено. Візуальні скриншоти Swagger/Postman не отримано через проблему запуску браузера. Потрібно додати їх після локального запуску.
