# Online Store REST API (Домашнее задание 2)



---

## Стек и требования

* **Python** 3.12+ 
* **FastAPI** `>=0.115.0,<1.0.0`
* **Uvicorn** (`uvicorn[standard]`) `>=0.30.0,<1.0.0`
* **SQLAlchemy** `>=2.0.0,<3.0.0`
* **Pydantic** `>=2.0.0,<3.0.0`
* **HTTPX** `>=0.27.0,<1.0.0` (для `TestClient` при автоматической проверке)

---

## Структура проекта

```text
project/
├── main.py             # Точка входа FastAPI, middleware (X-Process-Time) и 15 HTTP-маршрутов
├── database.py         # Подключение к SQLite (app.db), SessionLocal, Base, зависимость get_db()
├── models.py           # ORM-модели SQLAlchemy: User, Product, Order, OrderItem (связи 1:N)
├── schemas.py          # Pydantic-схемы Create / Update / Response и пользовательские валидаторы
├── repository.py       # CRUD-операции и проверки существования сущностей перед записью
├── requirements.txt    # Зависимости проекта
└── README.md           # Документация и инструкция запуска
```

---

## Модель данных и связи

Используется локальная база данных SQLite (`sqlite:///./app.db`). Таблицы создаются автоматически при старте приложения через `Base.metadata.create_all(bind=engine)`.

* **`users` (`User`)** — `id` (PK), `name` (`String(100)`), `age` (`Integer`).
* **`products` (`Product`)** — `id` (PK), `name` (`String(100)`), `price` (`Float`).
* **`orders` (`Order`)** — `id` (PK), `user_id` (FK → `users.id`).
* **`order_items` (`OrderItem`)** — `id` (PK), `order_id` (FK → `orders.id`), `product_id` (FK → `products.id`), `quantity` (`Integer`).

Связи **1:N**:

* `User` → `Order` (у одного пользователя может быть несколько заказов);
* `Order` → `OrderItem` (один заказ содержит одну или несколько позиций с товаром и количеством).

Для `Order.items` настроены `cascade="all, delete-orphan"` и `lazy="selectin"`.

---

## Установка и запуск

### 1. Создание виртуального окружения и установка зависимостей

**macOS / Linux:**

```bash
cd project
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

**Windows (PowerShell):**

```powershell
cd project
python3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install --upgrade pip
pip install -r requirements.txt
```

### 2. Запуск сервера

```bash
uvicorn main:app --reload


### 3. Интерактивная документация

* **Swagger UI:** `http://127.0.0.1:8000/docs`
* **ReDoc:** `http://127.0.0.1:8000/redoc`
---

## Основные эндпоинты (15 маршрутов)

### Users

| Метод | Путь | Описание | Успешный код |
| :--- | :--- | :--- | :--- |
| `POST` | `/users` | Создать пользователя | `201` |
| `GET` | `/users` | Получить список пользователей | `200` |
| `GET` | `/users/{id}` | Получить пользователя по `id` | `200` / `404` |
| `PATCH` | `/users/{id}` | Частично обновить пользователя | `200` / `404` |
| `DELETE` | `/users/{id}` | Удалить пользователя | `200` / `404` |

### Products

| Метод | Путь | Описание | Успешный код |
| :--- | :--- | :--- | :--- |
| `POST` | `/products` | Создать товар | `201` |
| `GET` | `/products` | Список товаров (опционально `?min_price=1000`) | `200` |
| `GET` | `/products/{id}` | Получить товар по `id` | `200` / `404` |
| `PATCH` | `/products/{id}` | Частично обновить товар | `200` / `404` |
| `DELETE` | `/products/{id}` | Удалить товар | `200` / `404` |

### Orders

| Метод | Путь | Описание | Успешный код |
| :--- | :--- | :--- | :--- |
| `POST` | `/orders` | Создать заказ с позициями (`items`) | `201` / `404` |
| `GET` | `/orders` | Получить список заказов | `200` |
| `GET` | `/orders/{id}` | Получить заказ по `id` | `200` / `404` |
| `PATCH` | `/orders/{id}` | Обновить `user_id` и/или полностью заменить `items` | `200` / `404` |
| `DELETE` | `/orders/{id}` | Удалить заказ | `200` / `404` |

---

## Примеры запросов

### 1. Создание пользователя (`POST /users`)

```json
{
  "name": "Анна",
  "age": 21
}
```

### 2. Создание товара (`POST /products`)

```json
{
  "name": "Механическая клавиатура",
  "price": 4500.0
}
```

### 3. Фильтрация товаров (`GET /products?min_price=1000`)

Возвращает все товары с ценой `>= 1000`.

### 4. Создание заказа (`POST /orders`)

```json
{
  "user_id": 1,
  "items": [
    { "product_id": 1, "quantity": 2 },
    { "product_id": 2, "quantity": 1 }
  ]
}
```

### 5. Частичное обновление (`PATCH /users/{id}` / `PATCH /orders/{id}`)

Обновляются только явно переданные поля (`model_dump(exclude_unset=True)`):

```json
{
  "age": 22
}
```

---

## Особенности реализации

* **Dependency Injection (`Depends(get_db)`):** для каждого запроса создаётся отдельная сессия SQLAlchemy, которая гарантированно закрывается в блоке `finally`.
* **Валидация (Pydantic 2.x):**
  * `name` очищается от крайних пробелов (`strip()`) и должен содержать минимум 2 непробельных символа;
  * `price` и `quantity` строго больше `0`, цена округляется до 2 знаков;
  * `age` находится в диапазоне `0..120`;
  * в `OrderCreate` и `OrderUpdate` список `items` не может быть пустым и не допускает дублирующихся `product_id`.
* **Middleware `X-Process-Time`:** для каждого HTTP-запроса измеряется время обработки через `time.perf_counter()` и добавляется заголовок `X-Process-Time` в ответ.
* **Обработка ошибок:**
  * `404 Not Found` — если объект по `id` не найден, либо при создании/обновлении заказа указан несуществующий `user_id` или `product_id`;
  * `422 Unprocessable Entity` — при ошибках валидации входных данных Pydantic/FastAPI.
