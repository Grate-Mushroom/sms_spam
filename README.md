# SMS Spam Classifier

Сервис определяет, является ли англоязычное SMS спамом. Пользователь
регистрируется, входит в личный кабинет, проверяет текст и видит свою
историю проверок. Модель использует TF-IDF и логистическую регрессию.

## Как устроен проект

- `web/` — сайт на Flask: регистрация, вход, форма проверки и история.
- `ml/` — API на FastAPI и скрипт обучения модели.
- `data/` — исходный набор данных для обучения.
- `migrations/` — миграции базы данных Alembic.
- `tests/` — автоматические тесты.
- `docker/` — Dockerfile для Flask и FastAPI.

Flask отправляет текст в FastAPI и сохраняет результат в PostgreSQL.
FastAPI обучает модель при сборке Docker-образа, поэтому заранее
создавать файл модели не нужно. Flask применяет миграции при запуске.

## Запуск в Windows

Нужен запущенный Docker Desktop с Docker Compose. Команды выполняются
в PowerShell из корня репозитория.

1. Скопируйте пример настроек:

   ```powershell
   Copy-Item .env.example .env
   ```

   Если `.env` уже существует, не перезаписывайте его. Для нового `.env`
   сгенерируйте ключ и замените `replace_with_random_secret` на вывод команды:

   ```powershell
   docker run --rm python:3.12-slim python -c "import secrets; print(secrets.token_hex(32))"
   ```

2. Соберите и запустите сервисы:

   ```powershell
   docker compose --env-file .env up --build -d
   docker compose --env-file .env ps
   ```

3. Откройте сайт: http://127.0.0.1:5000/. Зарегистрируйтесь, войдите,
   отправьте SMS и убедитесь, что результат появился в истории.

   Проверка состояния API: http://127.0.0.1:8000/health.
   Документация API: http://127.0.0.1:8000/docs.

## Тесты

Для запуска тестов на компьютере нужен `uv`. Оставьте Docker-сервисы
запущенными: интеграционные тесты обращаются к FastAPI.

```powershell
uv sync --locked --no-install-project
uv run --no-sync python -m pytest -q
```

## Логи и остановка

```powershell
docker compose --env-file .env logs --tail=50 flask fastapi
docker compose --env-file .env stop
```

Остановка не удаляет пользователей и историю. Не используйте
`docker compose down -v`, если хотите сохранить данные PostgreSQL.

## Источник данных

[SMS Spam Collection](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) —
T. Almeida и J. Hidalgo (2011), UCI Machine Learning Repository.
Лицензия: CC BY 4.0. Исходный файл включён без изменений.
