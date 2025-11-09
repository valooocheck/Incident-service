# Incident-service

# Сервис для работы с инцидентами. 

### Архитектурное решение:
- **серверная часть**: сервер на Fast API для обработки запросов и взаимодействия с базой данных;
- **база данных**: реляционная база данных PostgreSQL для хранения информации;
- **эндпоинты /api/v1/incidents/...**: для работы с инцидентами;
- **документация OpenAPI**: встроенная автоматически генерируемая документация FastAPI на основе спецификаций OpenAPI.

### Основные команда для запуска сервиса:
 **Создайте файл `.env` в корне в папке `src/`:**

   ```.dotenv
    DEBUG=True
    
    SERVICE_PORT=8000
    
    POSTGRES_USER=postgres
    POSTGRES_PASSWORD=postgres
    POSTGRES_HOST=incident_postgres
    POSTGRES_PORT=5432
    POSTGRES_NAME=incident_db
   ```



- **запуск сервиса в docker compose**: 
`make up` или `docker compose up -d`;


Более подробно все основные команды представлены в [Makefile](Makefile).

### Миграции:
- **создать миграцию**:
`alembic revision --autogenerate -m "migration1"`,

где `migration1` - имя миграции;
- **применить все миграции**: 
`alembic upgrade head`.


[http://0.0.0.0:8000/docs](http://0.0.0.0:8000/docs)