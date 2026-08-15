# Базовый образ с Python
FROM python:3.12-slim

# Устанавливаем зависимости для psycopg2 и прочего
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
 && rm -rf /var/lib/apt/lists/*

# Рабочая директория внутри контейнера
WORKDIR /app

# Копируем зависимости
COPY requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь проект (исправлено: COPY . . вместо COPY .. .)
COPY . .

# Переменные окружения Flask
ENV FLASK_APP=app.app
ENV FLASK_ENV=production
ENV PYTHONUNBUFFERED=1

# По умолчанию Flask будет слушать 0.0.0.0:8000
EXPOSE 8000

CMD ["python", "-m", "app.app"]