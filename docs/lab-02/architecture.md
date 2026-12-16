# ЛР №2 — Архітектурний план (чернетка)

## Технології
Python / FastAPI — типізовані REST-маршрути, DTO та OpenAPI.
SQLAlchemy — доступ до даних через ORM, Alembic — міграції.
PostgreSQL — реляційна цілісність, унікальні ключі та транзакції.
React — компонентний клієнтський SPA, React Router — маршрутизація, HTTP-клієнт — axios.
JWT — короткоживучий access token (30 хвилин), Argon2id — хешування паролів.
GitHub — контроль версій; Docker Compose — запропонований локальний запуск.
Стек є проєктним вибором, а не твердженням про встановлені версії чи виконаний запуск.

## C4: рівень 1 — контекст
```mermaid
flowchart LR
 E["Співробітник (Person)"] -->|"Перегляд власної техніки, заявки"| S["IT Asset Manager (Software System)"]
 I["IT-спеціаліст (Person)"] -->|"Облік та обслуговування"| S
 A["Адміністратор (Person)"] -->|"Керування ролями, записами"| S
```
Зовнішні системи у першій версії не передбачені.

## C4: рівень 2 — контейнери
```mermaid
flowchart LR
 U["Авторизований користувач"] -->|"HTTPS"| F
 subgraph S["IT Asset Manager"]
 F["Web SPA (React)"] -->|"HTTPS / REST JSON"| B["API (FastAPI / Python)"]
 B -->|"SQL / TCP через SQLAlchemy"| D[("PostgreSQL")]
 end
```

## C4: рівень 3 — компоненти API
```mermaid
flowchart TD
 F["React SPA"] --> C["API routers"]
 subgraph API["FastAPI"]
 C --> G["JWT / RBAC dependencies"]
 C --> A["Auth service"]
 C --> E["Asset service"]
 C --> H["Assignment service"]
 C --> T["Incident service"]
 C --> U["User service"]
 G --> R["Repositories"]
 A --> R
 E --> R
 H --> R
 T --> R
 U --> R
 end
 R --> D[("PostgreSQL")]
```
DTO забезпечують валідацію та відокремлюють API від моделей БД.

## ER-модель
```mermaid
erDiagram
 ROLES ||--o{ USERS : grants
 CATEGORIES ||--o{ ASSETS : classifies
 ASSETS ||--o{ ASSIGNMENTS : has
 USERS ||--o{ ASSIGNMENTS : receives
 ASSIGNMENTS ||--o{ INCIDENTS : concerns
 ROLES {
 int id PK
 string name UK
 }
 USERS {
 int id PK
 int role_id FK
 string email UK
 string password_hash
 string display_name
 }
 CATEGORIES {
 int id PK
 string name UK
 }
 ASSETS {
 int id PK
 int category_id FK
 string inventory_no UK
 string name
 string status
 string description
 }
 ASSIGNMENTS {
 int id PK
 int asset_id FK
 int user_id FK
 datetime assigned_at
 datetime returned_at
 }
 INCIDENTS {
 int id PK
 int assignment_id FK
 string description
 string status
 datetime created_at
 }
```
Ролі: employee, technician, admin. Стан обладнання: working, repair, retired. Статус заявки: new, in_progress, closed. Одне активне призначення на одиницю обладнання забезпечується частковим унікальним індексом (returned_at IS NULL). FK обмежують видалення записів з історією. Схема проєктується до 3НФ: категорії та ролі відокремлено, призначення і заявки зберігаються окремо.
