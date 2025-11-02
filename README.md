# Telegram to Bitrix24 Lead Reminder Bot

### Описание
Бот получает из Bitrix24 лиды со статусом "New", созданные более 2 часов назад.
Отправляет менеджеру список в Telegram и добавляет кнопки:
- Called → добавляет комментарий "manager called"
- Wrote → комментарий "manager wrote"
- Postpone 2h → создаёт задачу в Bitrix с дедлайном через 2 часа

### Установка
1. Клонировать репозиторий
2. Создать `.env` из `.env.example` и заполнить
3. Установить зависимости: `pip install -r requirements.txt`
