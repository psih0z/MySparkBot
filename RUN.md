# Быстрый старт Telegram-бота для Grafana

## Быстрое развертывание

1. Подготовьте конфигурационные файлы:
```bash
cp env.example .env
cp config.example.yaml config.yaml
```

2. Отредактируйте `.env` и `config.yaml` с вашими настройками

3. Запустите бота:
```bash
pip install -r requirements.txt
python src/main.py
```

## Для Docker:

```bash
# Сборка и запуск
docker build -t grafana-telegram-bot .
docker run --env-file .env -v $(pwd)/config.yaml:/app/config.yaml:ro -v $(pwd)/.env:/app/.env:ro grafana-telegram-bot
```

Или с Docker Compose:
```bash
docker-compose up -d
```

## Использование

1. Начните чат с вашим ботом в Telegram
2. Отправьте `/start` для просмотра доступных команд
3. Отправьте команду одной из панелей (например, `/gpu` или `/rq_by_user`)
4. Получите рендер изображения в Telegram

## Примечания

- Бот работает только с авторизованным пользователем (указанным в `.env`)
- Все панели настраиваются в `config.yaml`
- Для работы в Docker-сети используйте имена контейнеров вместо IP-адресов