# Task Manager (ВОТ проект)

## Локално пускане (етап 1)

Нужни са Python 3.12+ и Docker (само за базата).

1. База:

        docker run -d --name tasks-db -e POSTGRES_PASSWORD=devpass -e POSTGRES_DB=tasks -p 5432:5432 postgres:17-alpine

2. Зависимости (Linux/macOS):

        cd backend
        python -m venv .venv && source .venv/bin/activate
        pip install -r requirements-dev.txt
        export DB_PASSWORD=devpass FRONTEND_DIR=../frontend

   Windows (PowerShell):

        cd backend
        python -m venv .venv; .venv\Scripts\Activate.ps1
        pip install -r requirements-dev.txt
        $env:DB_PASSWORD="devpass"; $env:FRONTEND_DIR="../frontend"

3. Тестове и пускане:

        pytest
        uvicorn app.main:app --reload

Отвори http://localhost:8000 (API документация: /docs).
