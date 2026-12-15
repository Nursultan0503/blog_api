# Blog REST API

REST API для простого блога на Django и Django REST Framework с использованием PostgreSQL, JWT-аутентификации и автогенерации документации OpenAPI / Swagger.

## Стек технологий
- Python 3.14, Django 6.1.3, Django REST Framework
- PostgreSQL (`psycopg`)
- JWT (`djangorestframework-simplejwt`)
- Документация (`drf-spectacular`: Swagger UI / ReDoc)

## Как запустить локально

1. **Перейдите в папку проекта и активируйте виртуальное окружение:**
   ```bash
   cd blog_api
   source .venv/bin/activate.fish   # для fish (или source .venv/bin/activate для bash/zsh)
   pip install -r requirements.txt