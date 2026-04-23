"""
Консольный ассистент с поддержкой двух режимов:
1. Обычная модель через OpenAI-совместимый Chat Completions
2. Думающая модель Claude 4.5 Sonnet с отображением показателей reasoning
"""

import os
import sys

# Настройка кодировки вывода для Windows
sys.stdout.reconfigure(encoding='utf-8')
sys.stderr.reconfigure(encoding='utf-8')

from pathlib import Path
from typing import Optional
from dotenv import load_dotenv

from textagent import TextAgent, load_env as load_text_env
from testagent import TestAgent, load_env as load_test_env

def print_welcome():
    """Выводит приветственное сообщение при запуске."""
    print("=" * 60)
    print("  КОНСОЛЬНЫЙ ИИ-АССИСТЕНТ")
    print("  Подключение через ProxyAPI")
    print("=" * 60)
    print()
    print("Доступные команды:")
    print("  exit    - выход из программы")
    print("  clear  - очистить историю диалога")
    print("  switch - переключиться между моделями")
    print("  help   - показать эту справку")
    print()

def select_model_mode() -> int:
    """
    Запрашивает у пользователя выбор режима работы.

    Возвращает:
        1 - обычная модель (GPT)
        2 - думающая модель (Claude)
    """
    print("Выберите режим работы:")
    print("  1) Обычная модель (GPT)")
    print("  2) Думающая модель (Claude Sonnet 4)")
    print()

    while True:
        try:
            choice = input("Ваш выбор (1/2): ").strip()
        except EOFError:
            # Если ввод недоступен (например, в неинтерактивном режиме),
            # используем обычную модель по умолчанию
            print("Ввод недоступен, выбирается обычная модель (GPT) по умолчанию.")
            return 1

        if choice == "1":
            return 1
        elif choice == "2":
            return 2
        else:
            print("Пожалуйста, введите 1 или 2")

def run_chat(agent, mode: int):
    """
    Запускает главный цикл чата с ассистентом.
    
    Параметры:
        agent: экземпляр агента (TextAgent или TestAgent)
        mode: режим работы (1 - GPT, 2 - Claude)
    """
    print()
    print("-" * 60)
    if mode == 1:
        print("Режим: Обычная модель (GPT)")
    else:
        print("Режим: Думающая модель (Claude Sonnet 4)")
    print("-" * 60)
    print()

    model_name = "GPT" if mode == 1 else "Claude"
    print(f"[{model_name}] Напишите ваше сообщение (или 'exit' для выхода)")
    
    while True:
         try:
             try:
                 user_input = input(f"\nВы: ").strip()
             except EOFError:
                 # Если ввод недоступен, выходим из чата
                 print("\nВвод недоступен, выход из чата.")
                 break
             
             if not user_input:
                 continue
             
             if user_input.lower() == "exit":
                 print("\nДо свидания!")
                 break
             elif user_input.lower() == "clear":
                 agent.clear_history()
                 print("[История очищена]")
                 continue
             elif user_input.lower() == "switch":
                 print("\n[Переключение режима...]")
                 return
             elif user_input.lower() == "help":
                 print_welcome()
                 continue
             
             if mode == 2:
                 response, reasoning, completion = agent.generate_response(user_input)
                 print(f"\nАссистент: {response}")
                 print(f"[Reasoning: {reasoning} токенов | Ответ: {completion} токенов]")
             else:
                 response = agent.generate_response(user_input)
                 print(f"\nАссистент: {response}")
         
         except KeyboardInterrupt:
             print("\n\nДо свидания!")
             break
         except TimeoutError:
             print("\n[Ошибка: Превышен таймаут запроса]")
         except Exception as e:
             print(f"\n[Ошибка: {str(e)}]")
             continue

def show_history(agent):
    """Показывает историю диалога."""
    history = agent.get_history()
    if not history:
        print("[История пуста]")
        return
    
    print("\nИстория диалога:")
    print("-" * 40)
    for i, msg in enumerate(history):
        role = "Вы" if msg["role"] == "user" else "Ассистент"
        content = msg["content"][:100] + "..." if len(msg["content"]) > 100 else msg["content"]
        print(f"{i+1}. {role}: {content}")
    print("-" * 40)

def main():
    """Главная функция приложения."""
    os.chdir(Path(__file__).parent)
    
    env_path = Path(__file__).parent / ".env"
    load_dotenv(env_path)
    
    # Проверка API ключа
    api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key.startswith("sk-") or len(api_key) < 30:
        print("[ОШИБКА] API ключ не установлен или выглядит как заглушка.")
        print("Отредактируйте файл .env и поставьте реальный ключ от ProxyAPI.")
        print("Ключ должен начинаться с 'sk-' и быть длинным (~80 символов).")
        return
    
    print_welcome()
    
    while True:
        mode = select_model_mode()
        
        try:
            if mode == 1:
                config = load_text_env()
                print(f"\nПодключение к: {config['base_url']}")
                print(f"Модель: {config['model']}")
                agent = TextAgent(config)
            else:
                config = load_test_env()
                print(f"\nПодключение к: {config['base_url']}")
                print(f"Модель: {config['model']}")
                agent = TestAgent(config)
            
            run_chat(agent, mode)
            
            show_history(agent)
        
        except FileNotFoundError:
            print("\n[Ошибка: Файл .env не найден]")
            print("Создайте файл .env с необходимыми параметрами")
            break
        except ValueError as e:
            print(f"\n[Ошибка конфигурации: {str(e)}]")
            break
        except Exception as e:
            print(f"\n[Ошибка: {type(e).__name__}]")
            print(f"  Сообщение: {str(e)}")
            if hasattr(e, 'response') and e.response is not None:
                print(f"  HTTP статус: {e.response.status_code}")
                try:
                    err_data = e.response.json()
                    print(f"  Детали: {err_data}")
                except Exception:
                    print(f"  Тело: {e.response.text[:300]}")
            continue
        
        try:
            again = input("\nНачать новый диалог? (да/нет): ").strip().lower()
        except EOFError:
            # Если ввод недоступен, выходим
            print("\nВвод недоступен, выход.")
            break
        if again not in ["да", "yes", "y", "1"]:
            print("\nДо свидания!")
            break

if __name__ == "__main__":
    main()