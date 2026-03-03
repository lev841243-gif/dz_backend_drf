# Реализованные возможности API

## Основной функционал

✅ CRUD операции для объявлений
✅ Авторизация через Token Authentication
✅ Фильтрация по дате (created_at), автору (author) и статусу (status)
✅ Валидация: не более 10 открытых объявлений на пользователя
✅ Только автор может редактировать/удалять свои объявления

## Дополнительные возможности

### 1. Права для админов
- Админы (is_staff=True) могут редактировать и удалять любые объявления

### 2. Избранные объявления
- `POST /api/advertisements/{id}/add_to_favorites/` - добавить в избранное
- `POST /api/advertisements/{id}/remove_from_favorites/` - удалить из избранного
- Фильтр `?is_favorite=true` - показать только избранные объявления
- Автор не может добавить свое объявление в избранное

### 3. Статус DRAFT
- Объявления создаются со статусом DRAFT по умолчанию
- DRAFT объявления видны только их авторам
- Другие пользователи видят только OPEN и CLOSED объявления

## Примеры запросов

```http
# Добавить в избранное
POST http://localhost:8000/api/advertisements/1/add_to_favorites/
Authorization: Token YOUR_TOKEN

# Фильтр по избранным
GET http://localhost:8000/api/advertisements/?is_favorite=true
Authorization: Token YOUR_TOKEN

# Создать объявление (будет DRAFT)
POST http://localhost:8000/api/advertisements/
Authorization: Token YOUR_TOKEN
Content-Type: application/json

{
  "title": "Новое объявление",
  "description": "Описание"
}

# Опубликовать объявление (изменить статус на OPEN)
PATCH http://localhost:8000/api/advertisements/1/
Authorization: Token YOUR_TOKEN
Content-Type: application/json

{
  "status": "OPEN"
}
```
