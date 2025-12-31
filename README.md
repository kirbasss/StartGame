# StartGame API — Развёртывание с Docker

## Требования
- Docker
- Docker Compose

## Запуск проекта

1. Клонируйте репозиторий и перейдите в папку проекта

2. Поместите ваши CSV-файлы в папку `data/` (или создайте их, запустив `python generator.py`)

3. Запустите всё одной командой: `docker-compose up -d --build`

4. API доступно по адресу:
`http://localhost:8000`

Swagger-документация:
`http://localhost:8000/docs`

5. Удаление данных (полная очистка): `docker-compose down -v`