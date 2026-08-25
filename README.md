# Telegram Bot для Grafana Renders

Этот проект представляет собой Telegram-бота на Python, который генерирует рендеры виджетов из Grafana и отправляет их пользователю.

## Требования

- Python 3.8+
- Docker и Docker Compose (опционально)
- Telegram Bot Token (получить у @BotFather)
- Grafana Service Token
- Grafana Dashboard UID и Slug

## Настройка

1. Скопируйте `.env.example` в `.env` и заполните следующими данными:
   - `TELEGRAM_BOT_TOKEN`: токен вашего Telegram-бота
   - `GRAFANA_SERVICE_TOKEN`: сервисный токен Grafana
   - `TELEGRAM_ALLOWED_USER_ID`: ID Telegram-пользователя, который имеет доступ к боту

2. Скопируйте `config.example.yaml` в `config.yaml` и настройте параметры:
   - `server_url`: URL вашего Grafana-сервера (для контейнеров: `http://grafana:3000`)
   - `dashboard.uid`: UID вашего Grafana-дашборда
   - `dashboard.slug`: SLUG вашего Grafana-дашборда
   - `panels`: список панелей для рендеринга

3. Убедитесь, что ваша Grafana настроена на использование сервисных токенов и доступна по указанному URL.

## Запуск

### Без Docker (для дебага)

1. Установите зависимости:
```bash
pip install -r requirements.txt
```

2. Запустите бота:
```bash
python src/main.py
```

### С Docker

1. Соберите образ:
```bash
docker build -t grafana-telegram-bot .
```

2. Запустите контейнер:
```bash
docker run --env-file .env -v $(pwd)/config.yaml:/app/config.yaml:ro -v $(pwd)/.env:/app/.env:ro grafana-telegram-bot
```

### С Docker Compose

1. Убедитесь, что у вас есть `docker-compose.yml`
2. Установите переменные окружения в `.env`
3. Запустите бота:
```bash
docker-compose up -d
```

## Использование

1. Отправьте команду `/start` боту — получите список доступных команд
2. Отправьте команду вида `/gpu` или `/rq_by_user` (или любую другую из вашего config.yaml)
3. Бот отправит вам рендер изображения соответствующей панели Grafana

## Примечания

- Бот проверяет ID пользователя и обрабатывает запросы только от авторизованного пользователя
- Для получения ID пользователя можно воспользоваться ботом @userinfobot
- Для работы в Docker-сети убедитесь, что контейнер с ботом подключен к той же сети, что и контейнер Grafana