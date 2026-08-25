FROM python:3.11-slim

# Устанавливаем рабочую директорию
WORKDIR /app

# Устанавливаем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем исходный код
COPY src/ ./src/
COPY config.yaml .
COPY .env .

# Устанавливаем переменную окружения для логирования
ENV PYTHONUNBUFFERED=1

# Запускаем бота
CMD ["python", "src/main.py"]