# Инструкция по настройке и запуску Telegram-бота для Grafana

## Шаг 1: Подготовка конфигурационных файлов

### 1.1 Настройка .env файла

Скопируйте файл `env.example` в `.env`:
```bash
cp env.example .env
```

Откройте `.env` и заполните реальными данными:
```env
# Telegram bot token
TELEGRAM_BOT_TOKEN=ваш_токен_бота

# Grafana service token
GRAFANA_SERVICE_TOKEN=ваш_сервисный_токен_grafana

# Allowed Telegram user ID (can get via @userinfobot)
TELEGRAM_ALLOWED_USER_ID=ваш_id_пользователя
```

**Важно:** Никогда не публикуйте содержимое файла `.env` в открытом доступе!

### 1.2 Настройка config.yaml файла

Скопируйте файл `config.example.yaml` в `config.yaml`:
```bash
cp config.example.yaml config.yaml
```

Откройте `config.yaml` и настройте параметры под вашу инфраструктуру:
```yaml
grafana:
  server_url: "http://grafana:3000"  # URL вашего сервера Grafana
  dashboard:
    uid: "ваш_uid_дашборда"  # UID вашего Grafana-дашборда
    slug: "ваш_slug_дашборда"  # SLUG вашего Grafana-дашборда
  panels:
    - name: "gpu"  # Имя команды для бота
      panel_id: panel-1  # ID панели в Grafana
      org_id: 1
      from: "now-6h"
      to: "now"
      width: 1200
      height: 300
      tz: "Asia/Almaty"
    - name: "rq_by_user"  # Имя команды для бота
      panel_id: panel-8  # ID панели в Grafana
      org_id: 1
      from: "now-6h"
      to: "now"
      width: 1200
      height: 300
      tz: "Asia/Almaty"
```

## Шаг 2: Запуск без Docker (для разработки и тестирования)

1. Установите необходимые зависимости:
```bash
pip install -r requirements.txt
```

2. Запустите бота:
```bash
python src/main.py
```

Бот будет запущен и ожидать сообщения. Проверьте, что он отвечает на команду /start.

## Шаг 3: Запуск с Docker

### 3.1 Сборка Docker образа

1. Соберите Docker образ:
```bash
docker build -t grafana-telegram-bot .
```

2. Запустите контейнер:
```bash
docker run --env-file .env -v $(pwd)/config.yaml:/app/config.yaml:ro -v $(pwd)/.env:/app/.env:ro grafana-telegram-bot
```

### 3.2 С Docker Compose

1. Убедитесь, что у вас есть файл `docker-compose.yml`
2. Установите переменные окружения в `.env`
3. Запустите бота:
```bash
docker-compose up -d
```

## Шаг 4: Проверка работоспособности

1. Откройте Telegram и найдите вашего бота
2. Отправьте команду `/start`
3. Вы должны получить список доступных команд (например, `/gpu` и `/rq_by_user`)
4. Отправьте команду одной из панелей (например, `/gpu`)
5. Бот должен отправить вам изображение рендера соответствующей панели Grafana

## Решение проблем

### Бот не запускается

- Проверьте правильность токена в `.env` файле
- Убедитесь, что ID пользователя совпадает с вашим Telegram ID
- Проверьте доступность Grafana сервера по указанному URL

### Ошибки при получении рендеров

- Убедитесь, что сервисный токен Grafana имеет необходимые права доступа
- Проверьте правильность UID и SLUG дашборда в `config.yaml`
- Убедитесь, что указаны правильные ID панелей

### Проблемы с сетью при использовании Docker

- Убедитесь, что контейнер с ботом подключен к той же сети Docker, что и контейнер с Grafana
- Проверьте DNS-разрешение имени `grafana` внутри контейнера с ботом
- Убедитесь, что порт 3000 (или другой, если используется) открыт для внутренних соединений между контейнерами