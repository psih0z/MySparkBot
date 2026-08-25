#!/usr/bin/env python3
"""
Telegram Bot для генерации рендеров виджетов из Grafana
"""

import asyncio
import logging
import os
import yaml
import aiohttp
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Путь к конфигурационному файлу
CONFIG_FILE_PATH = os.path.join(os.path.dirname(__file__), '..', 'config.yaml')
ENV_FILE_PATH = os.path.join(os.path.dirname(__file__), '..', '.env')


def load_env():
    """Загрузка переменных окружения из .env файла"""
    try:
        from dotenv import load_dotenv

        # Проверяем существование файла
        if not os.path.exists(ENV_FILE_PATH):
            logger.warning(f"Файл .env не найден по пути: {ENV_FILE_PATH}")
            logger.warning("Попытка загрузки переменных окружения из системной переменной")
        else:
            load_dotenv(ENV_FILE_PATH)

        return {
            'TELEGRAM_BOT_TOKEN': os.getenv('TELEGRAM_BOT_TOKEN'),
            'GRAFANA_SERVICE_TOKEN': os.getenv('GRAFANA_SERVICE_TOKEN'),
            'TELEGRAM_ALLOWED_USER_ID': os.getenv('TELEGRAM_ALLOWED_USER_ID')
        }
    except Exception as e:
        logger.error(f"Ошибка при загрузке переменных окружения: {e}")
        raise


def load_config():
    """Загрузка конфигурации из YAML файла"""
    try:
        # Проверяем существование файла
        if not os.path.exists(CONFIG_FILE_PATH):
            raise FileNotFoundError(f"Файл конфигурации не найден по пути: {CONFIG_FILE_PATH}")

        with open(CONFIG_FILE_PATH, 'r', encoding='utf-8') as file:
            return yaml.safe_load(file)
    except yaml.YAMLError as e:
        logger.error(f"Ошибка парсинга YAML файла: {e}")
        raise
    except Exception as e:
        logger.error(f"Ошибка при загрузке конфигурации: {e}")
        raise


def get_allowed_panel_names(config):
    """Получение списка названий панелей из конфигурации"""
    panels = config.get('grafana', {}).get('panels', [])
    return [panel.get('name') for panel in panels]


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка команды /start"""
    config = load_config()
    panel_names = get_allowed_panel_names(config)
    
    # Формируем список доступных команд
    commands_list = "\n".join([f"/{name}" for name in panel_names])
    message = f"Добро пожаловать! Доступные команды:\n{commands_list}"
    
    await context.bot.send_message(chat_id=update.effective_message.chat_id, text=message)


async def handle_panel_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка команд для получения рендеров панелей"""
    try:
        # Получаем имя панели из команды
        command = update.effective_message.text[1:]  # Убираем символ "/"
        
        config = load_config()
        panels = config.get('grafana', {}).get('panels', [])
        
        # Ищем панель с указанным именем
        panel_config = None
        for panel in panels:
            if panel.get('name') == command:
                panel_config = panel
                break
        
        if not panel_config:
            # Если команда не найдена
            panel_names = get_allowed_panel_names(config)
            commands_list = ", ".join([f"/{name}" for name in panel_names])
            message = f"Неизвестная команда. Доступные команды: {commands_list}"
            await context.bot.send_message(chat_id=update.effective_message.chat_id, text=message)
            return
        
        # Генерируем URL для рендера
        grafana_config = config.get('grafana', {})
        server_url = grafana_config.get('server_url', '')
        dashboard = grafana_config.get('dashboard', {})
        uid = dashboard.get('uid', '')
        slug = dashboard.get('slug', '')
        
        # Формируем URL с параметрами
        panel_id = panel_config.get('panel_id', '')
        org_id = panel_config.get('org_id', 1)
        from_time = panel_config.get('from', 'now-6h')
        to_time = panel_config.get('to', 'now')
        width = panel_config.get('width', 1200)
        height = panel_config.get('height', 300)
        tz = panel_config.get('tz', '')
        
        render_url = f"{server_url}/render/d-solo/{uid}/{slug}?orgId={org_id}&panelId={panel_id}&from={from_time}&to={to_time}&width={width}&height={height}&tz={tz}"
        
        logger.info(f"Генерация рендера для команды {command}: {render_url}")
        
        # Делаем запрос к Grafana
        async with aiohttp.ClientSession() as session:
            headers = {
                'Authorization': f'Bearer {context.bot_data["GRAFANA_SERVICE_TOKEN"]}'
            }
            async with session.get(render_url, headers=headers) as response:
                if response.status == 200:
                    # Отправляем изображение пользователю
                    image_data = await response.read()
                    await context.bot.send_photo(
                        chat_id=update.effective_message.chat_id, 
                        photo=image_data
                    )
                    logger.info(f"Рендер для {command} успешно отправлен")
                else:
                    logger.error(f"Ошибка при запросе к Grafana: {response.status}")
                    await context.bot.send_message(
                        chat_id=update.effective_message.chat_id,
                        text=f"Ошибка при получении рендера: {response.status}"
                    )
    except Exception as e:
        logger.error(f"Ошибка при обработке команды {command}: {e}")
        await context.bot.send_message(
            chat_id=update.effective_message.chat_id,
            text=f"Ошибка при выполнении запроса к Grafana: {str(e)}"
        )


async def handle_unknown_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка неизвестных команд и обычных сообщений"""
    # Получаем список доступных команд
    config = load_config()
    panel_names = get_allowed_panel_names(config)
    commands_list = "\n".join([f"/{name}" for name in panel_names])
    
    message = (
        f"Бот может обрабатывать только команды.\n"
        f"Доступные команды:\n"
        f"{commands_list}"
    )
    
    await context.bot.send_message(chat_id=update.effective_message.chat_id, text=message)


async def check_user_authorization(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Проверка авторизации пользователя по ID"""
    try:
        user_id = update.effective_user.id
        allowed_user_id = context.bot_data["TELEGRAM_ALLOWED_USER_ID"]

        logger.info(f"Проверка авторизации: user_id={user_id}, allowed_user_id={allowed_user_id}")

        # Преобразуем ID в int для сравнения
        allowed_user_id = int(allowed_user_id)
        user_id = int(user_id)
        
        if user_id != allowed_user_id:
            logger.warning(f"Попытка доступа от неавторизованного пользователя: {user_id}")
            return False

        return True
    except Exception as e:
        logger.error(f"Ошибка при проверке авторизации: {e}")
        return False


def main():
    """Основная функция запуска бота"""
    try:
        # Загружаем переменные окружения
        env_vars = load_env()

        # Проверяем обязательные переменные окружения
        required_env_vars = ['TELEGRAM_BOT_TOKEN', 'GRAFANA_SERVICE_TOKEN', 'TELEGRAM_ALLOWED_USER_ID']
        for var in required_env_vars:
            if not env_vars[var]:
                raise ValueError(f"Переменная окружения {var} не установлена")

        # Загружаем конфигурацию
        try:
            config = load_config()
            logger.info("Конфигурация успешно загружена")
        except Exception as e:
            raise ValueError(f"Ошибка при загрузке конфигурационного файла: {e}")

        # Создаем приложение бота
        application = ApplicationBuilder().token(env_vars['TELEGRAM_BOT_TOKEN']).build()

        # Добавляем данные в контекст бота
        application.bot_data['TELEGRAM_ALLOWED_USER_ID'] = int(env_vars['TELEGRAM_ALLOWED_USER_ID'])
        application.bot_data['GRAFANA_SERVICE_TOKEN'] = env_vars['GRAFANA_SERVICE_TOKEN']
        logger.info("Контекст бота инициализирован")

        # Создаем обработчик для проверки авторизации
        async def auth_wrapper(update, context):
            if await check_user_authorization(update, context):
                return True
            else:
                # Отправляем сообщение об отказе в доступе
                await context.bot.send_message(
                    chat_id=update.effective_message.chat_id,
                    text="У вас нет разрешения на использование этого бота."
                )
                return False

        # Добавляем обработчики команд
        start_handler = CommandHandler('start', start)
        application.add_handler(start_handler)

        # Добавляем обработчики команд для панелей
        panel_names = get_allowed_panel_names(config)
        logger.info(f"Доступные команды панелей: {panel_names}")

        for panel_name in panel_names:
            # Используем замыкание для захвата panel_name
            async def handler(update, context, name=panel_name):
                # Проверяем авторизацию перед обработкой команды
                if await auth_wrapper(update, context):
                    await handle_panel_command(update, context)

            application.add_handler(CommandHandler(panel_name, handler))

        # Обработчик неизвестных команд и обычных сообщений
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_unknown_command))

        # Запуск бота
        logger.info("Бот запущен и готов к работе")
        application.run_polling()
    except Exception as e:
        logger.error(f"Критическая ошибка при запуске бота: {e}")
        raise


if __name__ == '__main__':
    main()