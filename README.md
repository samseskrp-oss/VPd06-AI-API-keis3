# Консольный ИИ-Ассистент

Консольное приложение для работы с AI моделями через ProxyAPI. Поддерживает диалоговый режим с сохранением контекста и переключение между обычной и думающей моделью.

## Возможности

- **Режимы работы:**
  - Обычная модель (GPT через OpenAI API)
  - Думающая модель (Claude Sonnet 4 через OpenAI совместимый API)
- Сохранение истории диалога между запросами
- Команды управления: `exit`, `clear`, `switch`, `help`
- Конфигурация через `.env` файл
- Обработка ошибок и таймаутов
- Подробные логи запуска

## Установка

1. Создать виртуальное окружение (если ещё не создано):
   ```bash
   python -m venv venv
   ```

2. Активировать venv:
   ```bash
   venv\Scripts\Activate.ps1
   ```
   или без активации:
   ```bash
   venv\Scripts\python.exe
   ```

3. Установить зависимости:
   ```bash
   pip install -r requirements.txt
   ```

## Настройка

1. Зарегистрируйтесь на [proxyapi.ru](https://proxyapi.ru)
2. Получите API ключ в разделе **"Ключи API"**
3. Скопируйте `.env.example` в `.env`:
   ```bash
   copy .env.example .env
   ```
4. Вставьте ваш API ключ в `.env`:
   ```
   OPENAI_API_KEY=sk-ваш_реальный_ключ
   ```
5. **Важно:** Если модель `gpt-4o-mini` выдаёт ошибку `Cannot read image.png`, измените на `gpt-4o`:
   ```
   MODEL_GPT=gpt-4o
   ```

## Запуск

```bash
venv\Scripts\python.exe main.py
```

Или без активации:
```bash
venv\Scripts\python.exe main.py
```

## Использование

1. При запуске выберите режим:
   - `1` - Обычная модель (GPT)
   - `2` - Думающая модель (Claude)

2. Вводите сообщения. Для выхода введите `exit`.

3. Доступные команды:
   - `exit` – завершить программу
   - `clear` – очистить историю диалога
   - `switch` – переключить режим модели
   - `help` – показать справку

## Структура проекта

```
├── .env              # Конфигурация (API ключ, URL, модели)
├── .env.example      # Пример конфигурации
├── requirements.txt  # Зависимости
├── textagent.py      # Агент для GPT (OpenAI)
├── testagent.py      # Агент для Claude (Anthropic)
├── main.py           # Главный CLI интерфейс
└── README.md         # Этот файл
```

## Технологии

- Python 3.10+
- OpenAI Python SDK (v1+)
- ProxyAPI (агрегатор AI моделей)
- python-dotenv для загрузки конфигурации

## Устранение неполадок

### Ошибка 401 Invalid API Key
- Убедитесь, что ключ вставлен полностью (длинный, начинается с `sk-`)
- Ключ должен быть именно от **ProxyAPI**, а не от OpenAI напрямую
- Проверьте отсутствие кавычек и пробелов в `.env`

### Ошибка "Cannot read image.png (this model does not support image input)"
- Измените `MODEL_GPT` с `gpt-4o-mini` на `gpt-4o` в файле `.env`
- Это связано с ограничениями модели `gpt-4o-mini` через ProxyAPI

### Ошибки кодировки в Windows
- В PowerShell выполните: `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`
- Используйте `sys.stdout.reconfigure(encoding='utf-8')` (уже добавлено)

### Таймаут запроса
- Увеличьте `REQUEST_TIMEOUT` в `.env` (по умолчанию 60 секунд)

### Ошибка 404 "Not Found" при выборе Claude
- **Причина:** Неправильная конфигурация URL или модели
- **Решение:** Проверьте что в `.env` файле:
  - `ANTHROPIC_BASE_URL=https://openai.api.proxyapi.ru/v1`
  - `MODEL_CLAUDE=claude-sonnet-4-20250514`
- **Статус:** ✅ Исправлено - Claude теперь работает через OpenAI совместимый API

## Примечания

- При первом запуске обязательно укажите реальный API ключ в `.env`
- Таймаут запросов можно изменить в `.env`
- Для Claude 4.5 Sonnet отображаются статистики по reasoning (токены размышлений)