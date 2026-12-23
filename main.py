import ctypes
import os
import sys
import time
import traceback

import memory
import overlay


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        return False


def check_admin():
    if is_admin():
        return
    print("=" * 50)
    print("ОШИБКА: Скрипт должен быть запущен от имени администратора!")
    print("=" * 50)
    print("\nКак исправить:")
    print("1. Закройте PyCharm")
    print("2. Нажмите правой кнопкой на ярлык PyCharm")
    print("3. Выберите 'Запуск от имени администратора'")
    print("4. Откройте проект и запустите скрипт снова")
    input("\nНажмите Enter для выхода...")
    sys.exit(1)


def main():
    check_admin()

    print("Загрузка оффсетов...")
    print("Ожидание запуска CS2...")

    game = memory.Game()
    game.connect()
    time.sleep(1)
    os.system("cls")
    print("Чит активирован! Нажмите F2 для выхода.")

    app = overlay.Overlay(game.esp)
    app.start()


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nПрограмма прервана пользователем")
    except Exception as e:
        print(f"Ошибка: {e}")
        traceback.print_exc()
        input("Нажмите Enter для выхода...")
