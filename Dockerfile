# Используем официальный образ Python 3.11
FROM python:3.11-slim

# Устанавливаем таймзону (важно для напоминаний)
ENV TZ=Europe/Moscow
RUN ln -snf /usr/share/zoneinfo/$TZ /etc/localtime && echo $TZ > /etc/timezone

# Устанавливаем зависимости ОС (для некоторых пакетов)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Рабочая директория
WORKDIR /app

# Копируем зависимости первыми (для кэширования)
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Копируем остальные файлы
COPY . .

# Создаём файл базы, если его нет (чтобы избежать ошибок прав)
RUN touch manicure.db

# Запуск бота
CMD ["python", "main.py"]
