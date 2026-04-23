import os
import sys

# Настройка кодировки вывода для Windows
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

from pathlib import Path
from typing import List, Dict, Optional, Tuple
from openai import OpenAI
from dotenv import load_dotenv

def load_env():
    """Загружает переменные окружения из .env файла."""
    env_path = Path(__file__).parent / ".env"
    load_dotenv(env_path)
    return {
        "api_key": os.getenv("OPENAI_API_KEY", ""),
        "base_url": os.getenv("ANTHROPIC_BASE_URL", "https://api.proxyapi.ru/anthropic/v1"),
        "model": os.getenv("MODEL_CLAUDE", "claude-sonnet-4-20250514"),
        "system_prompt": os.getenv("SYSTEM_PROMPT", "Ты полезный ассистент."),
        "timeout": int(os.getenv("REQUEST_TIMEOUT", "60"))
    }

class TestAgent:
    """
    Класс для работы с думающей моделью Claude 4.5 Sonnet.
    Поддерживает отображение показателей reasoning.
    """
    
    def __init__(self, config: Optional[Dict] = None):
        """
        Инициализация агента.
        
        Параметры:
            config: словарь с конфигурацией. Если не передан, загружается из .env
        """
        if config is None:
            config = load_env()
        
        self.api_key = config["api_key"]
        self.base_url = config["base_url"]
        self.model = config["model"]
        self.system_prompt = config["system_prompt"]
        self.timeout = config["timeout"]
        
        self.client = OpenAI(
            api_key=self.api_key,
            base_url=self.base_url,
            timeout=self.timeout
        )
        
        self.conversation_history: List[Dict] = []
        self.reasoning_tokens = 0
        self.completion_tokens = 0
    
    def generate_response(self, user_message: str, show_reasoning: bool = True) -> Tuple[str, int, int]:
        """
        Отправляет сообщение в модель и получает ответ с отображением reasoning.
        
        Параметры:
            user_message: текст сообщения от пользователя
            show_reasoning: показывать ли показатели размышлений
            
        Возвращает:
            Кортеж (ответ ассистента, количество токенов размышления, количество токенов ответа)
        """
        messages = [{"role": "system", "content": self.system_prompt}]
        
        for msg in self.conversation_history:
            messages.append(msg)
        
        messages.append({"role": "user", "content": user_message})
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            max_tokens=4096
        )
        
        assistant_message = response.choices[0].message.content
        
        # Если ответ мультимодальный (список), извлекаем только текст
        if isinstance(assistant_message, list):
            text_parts = []
            for part in assistant_message:
                if hasattr(part, 'text'):
                    text_parts.append(part.text)
                elif isinstance(part, dict) and 'text' in part:
                    text_parts.append(part['text'])
            assistant_message = " ".join(text_parts)
        
        usage = response.usage
        if usage is None:
            self.reasoning_tokens = 0
            self.completion_tokens = 0
        else:
            # Попытка получить reasoning/thinking токены
            self.reasoning_tokens = getattr(usage, 'reasoning_tokens', 
                                           getattr(usage, 'thinking_tokens', 0))
            # Получение токенов ответа
            self.completion_tokens = getattr(usage, 'completion_tokens', 
                                            getattr(usage, 'output_tokens', 0))
        
        self.conversation_history.append({"role": "user", "content": user_message})
        self.conversation_history.append({"role": "assistant", "content": assistant_message})
        
        return assistant_message, self.reasoning_tokens, self.completion_tokens
    
    def generate_response_simple(self, user_message: str) -> str:
        """
        Упрощенная версия generate_response без отображения reasoning.
        
        Параметры:
            user_message: текст сообщения от пользователя
            
        Возвращает:
            Ответ ассистента в виде строки
        """
        result, _, _ = self.generate_response(user_message, show_reasoning=False)
        return result
    
    def clear_history(self):
        """Очищает историю диалога."""
        self.conversation_history.clear()
        self.reasoning_tokens = 0
        self.completion_tokens = 0
    
    def get_history(self) -> List[Dict]:
        """Возвращает копию истории диалога."""
        return self.conversation_history.copy()
    
    def get_usage_stats(self) -> Dict[str, int]:
        """Возвращает статистику использования токенов."""
        return {
            "reasoning_tokens": self.reasoning_tokens,
            "completion_tokens": self.completion_tokens
        }
    
    def set_system_prompt(self, prompt: str):
        """Устанавливает новый системный промпт."""
        self.system_prompt = prompt
    
    def set_model(self, model: str):
        """Устанавливает модель для генерации."""
        self.model = model


if __name__ == "__main__":
    config = load_env()
    print("Конфигурация загружена:")
    print(f"  API URL: {config['base_url']}")
    print(f"  Модель: {config['model']}")
    print(f"  Таймаут: {config['timeout']} сек")
    print("\nТестовый запуск с Claude...")
    
    agent = TestAgent(config)
    
    response, reasoning, completion = agent.generate_response("Привет! Как дела?")
    print(f"\nАссистент: {response}")
    print(f"Токены размышления: {reasoning}")
    print(f"Токены ответа: {completion}")