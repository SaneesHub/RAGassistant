# Используем официальный легковесный образ Python
FROM python:3.11-slim

# Устанавливаем системные зависимости, необходимые для компиляции драйверов БД (psycopg2)
RUN apt-get update && apt-get install -y \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Создаем рабочую директорию
WORKDIR /app

# Копируем файл зависимостей и устанавливаем их
# Делаем это ДО копирования кода для кэширования слоев Docker
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем исходный код нашего микросервиса
COPY . .

# Открываем порт 8000 для связи внутри сети docker-compose
EXPOSE 8000

# Запускаем FastAPI через ASGI-сервер Uvicorn
# Устанавливаем увеличенный таймаут (--timeout-keep-alive), 
# так как генерация на CPU может занимать значительное время
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000", "--timeout-keep-alive", "120"]