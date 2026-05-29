# Mini Hotel Booking API

Компактный учебный backend-сервис на Python, Django, Django REST Framework и PostgreSQL.

## Структура

- `hotel_booking/` — настройки Django-проекта и корневые URL.
- `bookings/` — приложение с моделями, сериализаторами, viewset-ами, URL и тестами.
- `bookings/migrations/` — миграции для `Hotel`, `Room`, `Booking`.
- `docker-compose.yml` — запуск `app` и `postgres`.

## Запуск через Docker Compose

```bash
cp .env.example .env
docker compose up -d db
docker compose run --rm app python manage.py migrate
docker compose up app
```

API будет доступно на `http://localhost:8000`.

## Тесты

```bash
docker compose run --rm app python manage.py test
```

## Endpoints

- `GET/POST /api/hotels/`
- `GET/PUT/PATCH/DELETE /api/hotels/{id}/`
- `GET/POST /api/rooms/`
- `GET/PUT/PATCH/DELETE /api/rooms/{id}/`
- `GET /api/hotels/{hotel_id}/rooms/`
- `GET/POST /api/bookings/`
- `GET /api/bookings/{id}/`
- `POST /api/bookings/{id}/cancel/`

## Пример создания бронирования

```json
{
  "room": 1,
  "guest_name": "Ivan Petrov",
  "guest_email": "ivan@example.com",
  "date_from": "2026-06-01",
  "date_to": "2026-06-03"
}
```

`total_price` считается автоматически как количество ночей, умноженное на цену комнаты за ночь.
