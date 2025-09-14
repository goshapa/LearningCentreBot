
import asyncio
import json
import os
from typing import Dict, Any, Optional
from datetime import datetime
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, FSInputFile
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
import logging


logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

with open('questions.json', 'r', encoding='utf-8') as file:
    test_data = json.load(file)


class TestStates(StatesGroup):
    menu = State()
    waiting_name = State()
    level_selection = State()
    testing = State()
    results = State()


class AdminStates(StatesGroup):
    admin_menu = State()
    viewing_stats = State()


TOKEN = ('8413237891:AAF2syu9k7rwexhGMFyGnuk_sc2sL0JkdTM')


bot = Bot(token=TOKEN)
storage = MemoryStorage()
dp = Dispatcher(storage=storage)


ADMIN_IDS = [7620405751]  


STATS_FILE = 'test_statistics.json'

def load_statistics():
    """Загрузка статистики из файла"""
    try:
        if os.path.exists(STATS_FILE):
            with open(STATS_FILE, 'r', encoding='utf-8') as file:
                return json.load(file)
    except Exception as e:
        logger.error(f"Ошибка загрузки статистики: {e}")
    return []

def save_statistics(stats):
    """Сохранение статистики в файл"""
    try:
        with open(STATS_FILE, 'w', encoding='utf-8') as file:
            json.dump(stats, file, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Ошибка сохранения статистики: {e}")

def get_result_interpretation(percentage):
    """Интерпретация результата теста"""
    if percentage >= 90:
        return "Отличное знание уровня"
    elif percentage >= 80:
        return "Хорошее знание уровня"
    elif percentage >= 70:
        return "Удовлетворительное знание"
    elif percentage >= 60:
        return "Базовое знание"
    elif percentage >= 50:
        return "Слабое знание"
    else:
        return "Необходимо изучение с основ"

def add_test_result(user_id, username, name, level, score, total, percentage):
    """Добавление результата теста в статистику"""
    stats = load_statistics()
    result = {
        "user_id": user_id,
        "username": username,
        "name": name,
        "level": level,
        "score": score,
        "total": total,
        "percentage": percentage,
        "timestamp": datetime.now().isoformat(),
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    stats.append(result)
    save_statistics(stats)

def get_welcome_message():
    return """
🎓 Добро пожаловать в MyStep!

MyStep - это современная языковая школа с опытными преподавателями, включая Mr.Abduhamid, Mr.Saidkarim их уровень IELTS - 8.5!

Наши преимущества:
• Инновационная методика обучения
• Индивидуальный подход к каждому студенту
• Опытные преподаватели-носители языка
• Удобное расписание занятий

Чтобы записаться на курсы,напишите администрации :
Телефон: +998 99 713 50 05 
Telegram: @mystep_admin

Выберите одно из действий:
"""

def get_main_menu_keyboard():
    
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="📚 Узнать про курсы", callback_data="courses"))
    builder.add(InlineKeyboardButton(text="💰 Узнать стоимость", callback_data="pricing"))
    builder.add(InlineKeyboardButton(text="🧠 Проверить мой уровень", callback_data="level_test"))
    builder.adjust(1)
    return builder.as_markup()

def get_courses_keyboard():

    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🇬🇧 General English", callback_data="general_english"))
    builder.add(InlineKeyboardButton(text="🎯 IELTS", callback_data="ielts"))
    builder.add(InlineKeyboardButton(text="📖 Other Courses", callback_data="other_courses"))
    builder.add(InlineKeyboardButton(text="◀️ Назад в меню", callback_data="back_to_menu"))
    builder.adjust(1)
    return builder.as_markup()

def get_other_courses_keyboard():

    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="📊 SAT", callback_data="course_sat"))
    builder.add(InlineKeyboardButton(text="📈 PRE-SAT", callback_data="course_presat"))
    builder.add(InlineKeyboardButton(text="⚖️ DTM (Lawyer) - ОГП", callback_data="course_dtm_law_ogp"))
    builder.add(InlineKeyboardButton(text="📚 DTM (Lawyer) - История", callback_data="course_dtm_law_history"))
    builder.add(InlineKeyboardButton(text="🧬 DTM (Medicine) - Биология", callback_data="course_dtm_med_bio"))
    builder.add(InlineKeyboardButton(text="🧪 DTM (Medicine) - Химия", callback_data="course_dtm_med_chem"))
    builder.add(InlineKeyboardButton(text="📝 DTM (Humanities) - Русский", callback_data="course_dtm_hum_rus"))
    builder.add(InlineKeyboardButton(text="⚡ DTM (Technical) - Физика", callback_data="course_dtm_tech_phys"))
    builder.add(InlineKeyboardButton(text="🔢 DTM (Technical) - Математика", callback_data="course_dtm_tech_math"))
    builder.add(InlineKeyboardButton(text="◀️ Назад к курсам", callback_data="courses"))
    builder.adjust(1)
    return builder.as_markup()

def get_level_selection_keyboard():
    
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="Beginner (A1)", callback_data="test_beginner"))
    builder.add(InlineKeyboardButton(text="Elementary (A2)", callback_data="test_elementary"))
    builder.add(InlineKeyboardButton(text="Pre-Intermediate (A2+)", callback_data="test_preintermediate"))
    builder.add(InlineKeyboardButton(text="Intermediate (B1)", callback_data="test_intermediate"))
    builder.add(InlineKeyboardButton(text="Upper-Intermediate (B2)", callback_data="test_upperintermediate"))
    builder.add(InlineKeyboardButton(text="Advanced (C1)", callback_data="test_advanced"))
    builder.add(InlineKeyboardButton(text="◀️ Назад в меню", callback_data="back_to_menu"))
    builder.adjust(1)
    return builder.as_markup()

def get_answer_keyboard(question_id: int):
    
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="A", callback_data=f"answer_{question_id}_0"))
    builder.add(InlineKeyboardButton(text="B", callback_data=f"answer_{question_id}_1"))
    builder.add(InlineKeyboardButton(text="C", callback_data=f"answer_{question_id}_2"))
    builder.adjust(3)
    return builder.as_markup()

async def send_welcome_message(message_or_callback, is_callback=False):
    
    welcome_text = get_welcome_message()
    keyboard = get_main_menu_keyboard()
    
   
    photo_path = "welcome_image.png"
    
    if is_callback:
        try:
            await message_or_callback.message.edit_text(
                welcome_text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Ошибка редактирования сообщения: {e}")
            await message_or_callback.message.answer(
                welcome_text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )
    else:
        try:
           
            if os.path.exists(photo_path):
                photo = FSInputFile(photo_path)
                await message_or_callback.answer_photo(
                    photo=photo,
                    caption=welcome_text,
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
            else:
                
                await message_or_callback.answer(
                    welcome_text,
                    reply_markup=keyboard,
                    parse_mode="HTML"
                )
        except Exception as e:
            logger.error(f"Ошибка отправки изображения: {e}")
            await message_or_callback.answer(
                welcome_text,
                reply_markup=keyboard,
                parse_mode="HTML"
            )

def get_admin_menu_keyboard():
    """Создает клавиатуру админ-панели"""
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="📊 Статистика тестов", callback_data="admin_stats"))
    builder.add(InlineKeyboardButton(text="📝 Экспорт данных", callback_data="admin_export"))
    builder.add(InlineKeyboardButton(text="◀️ Назад", callback_data="back_to_menu"))
    builder.adjust(1)
    return builder.as_markup()

@dp.message(Command("start"))
async def start_handler(message: types.Message, state: FSMContext):
    """Обработчик команды /start"""
    await state.set_state(TestStates.menu)
    await send_welcome_message(message)

@dp.message(Command("admin"))
async def admin_handler(message: types.Message, state: FSMContext):
    """Обработчик команды /admin"""
    if not message.from_user or message.from_user.id not in ADMIN_IDS:
        await message.answer("❌ У вас нет доступа к админ-панели.")
        return
    
    await state.set_state(AdminStates.admin_menu)
    
    admin_text = """
🔧 <b>Админ-панель MyStep</b>

Добро пожаловать в панель администратора!

Доступные функции:
• Просмотр статистики тестов
• Экспорт данных пользователей
"""
    
    await message.answer(
        admin_text,
        reply_markup=get_admin_menu_keyboard(),
        parse_mode="HTML"
    )

@dp.callback_query(F.data == "courses")
async def handle_courses(callback: types.CallbackQuery):
    """Обработка запроса курсов"""
    courses_text = """
📚 <b>Выберите направление обучения:</b>

🎯 Каждое направление разработано с учетом специфических требований и целей студентов.

Выберите подходящий курс:
"""
    
    try:
        await callback.message.edit_text(
            courses_text,
            reply_markup=get_courses_keyboard(),
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Ошибка редактирования сообщения: {e}")
        await callback.message.answer(
            courses_text,
            reply_markup=get_courses_keyboard(),
            parse_mode="HTML"
        )
    await callback.answer()

@dp.callback_query(F.data == "general_english")
async def handle_general_english(callback: types.CallbackQuery):
    """Обработка General English"""
    text = """
🇬🇧 <b>General English - Крепкая база для вашего будущего!</b>

🎯 <b>Зачем нужна база General English?</b>
💡 <b>Представьте дом без фундамента</b> - он не простоит и дня. Так же и с английским!

🚀 <b>Что вы получите с крепкой базой:</b>
✅ <b>Уверенность в общении</b> - никаких языковых барьеров
✅ <b>Правильное произношение</b> с самого начала
✅ <b>Грамматическую основу</b> для сложных конструкций
✅ <b>Богатый словарный запас</b> - 2500+ активных слов
✅ <b>Подготовку к IELTS/SAT</b> без стресса и пробелов

💪 <b>Почему именно MyStep General English:</b>
🎯 Программа от A1 до B2 за 8 месяцев
👨‍🏫 Преподаватели с международными сертификатами
📱 Современные методики + интерактивные задания
🗣️ 60% времени - разговорная практика
📊 Еженедельный контроль прогресса

💎 <b>Стоимость: 850.000 UZS</b>

<b>🔥 Инвестируйте в фундамент сегодня - пожинайте плоды всю жизнь!</b>
"""
    
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="◀️ Назад к курсам", callback_data="courses"))
    
    await callback.message.edit_text(
        text,
        reply_markup=builder.as_markup(),
        parse_mode="HTML"
    )
    await callback.answer()

@dp.callback_query(F.data == "ielts")
async def handle_ielts(callback: types.CallbackQuery):
    """Обработка IELTS"""
    text = """
🎯 <b>IELTS - Ваш билет в мир возможностей!</b>

🌍 <b>Зачем вам нужен IELTS?</b>
🎓 <b>Университеты мечты ждут вас!</b>
• Гарвард, Оксфорд, Кембридж требуют IELTS 7.0+
• Стипендии до $50,000 в год с высоким баллом
• Поступление в ТОП-100 университетов мира

💼 <b>Карьерные перспективы:</b>
• Работа в международных компаниях
• Зарплаты в 5-10 раз выше среднего
• Миграция в Канаду, Австралию, UK

🚀 <b>Почему MyStep IELTS - ваш выбор №1:</b>
🏆 <b>Результаты наших студентов:</b>
• Средний балл: 7.2 (выше среднемирового!)
• 89% получают нужный балл с первой попытки
• Рекорд школы: 8.5 балла за 4 месяца

    <b>Экспертная подготовка:</b>
    Преподаватели с IELTS 8.5+ и международным опытом
    Авторские методики для каждого модуля
    Mock tests каждую неделю в реальных условиях
    Персональная стратегия достижения цели

💎 <b>Стоимость: 850.000 UZS</b>

<b> Не ждите - ваше будущее начинается сегодня!</b>
"""
    
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="◀️ Назад к курсам", callback_data="courses"))
    
    await callback.message.edit_text(
        text,
        reply_markup=builder.as_markup(),
        parse_mode="HTML"
    )
    await callback.answer()

@dp.callback_query(F.data == "other_courses")
async def handle_other_courses(callback: types.CallbackQuery):
    """Обработка других курсов"""
    text = """
📖 <b>Дополнительные курсы MyStep:</b>

Специализированные программы для поступления в вузы и подготовки к экзаменам:
"""
    
    await callback.message.edit_text(
        text,
        reply_markup=get_other_courses_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()

@dp.callback_query(F.data == "pricing")
async def handle_pricing(callback: types.CallbackQuery):
    """Обработка запроса стоимости"""
    pricing_text = """
💰 <b>Стоимость обучения:</b>

🇬🇧 <b>Языковые курсы:</b>
• General English: 850.000 UZS
• IELTS: 850.000 UZS

📊 <b>Подготовка к SAT:</b>
• SAT: 1.500.000 UZS
• PRE-SAT: 1.500.000 UZS

🎓 <b>DTM курсы (каждый):</b>
• DTM (Lawyer) - ОГП: 850.000 UZS
• DTM (Lawyer) - История: 850.000 UZS
• DTM (Medicine) - Биология: 850.000 UZS
• DTM (Medicine) - Химия: 850.000 UZS
• DTM (Humanities) - Русский: 850.000 UZS
• DTM (Technical) - Физика: 850.000 UZS
• DTM (Technical) - Математика: 850.000 UZS


"""
    
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="◀️ Назад в меню", callback_data="back_to_menu"))
    
    await callback.message.answer(  
        pricing_text,
        reply_markup=builder.as_markup(),
        parse_mode="HTML"
    )
    await callback.answer()

@dp.callback_query(F.data == "level_test")
async def handle_level_test_start(callback: types.CallbackQuery, state: FSMContext):
    """Начало процесса тестирования уровня"""
    await state.set_state(TestStates.waiting_name)
    
    text = """
🧠 <b>Тест на определение уровня английского языка</b>

Этот тест поможет определить ваш текущий уровень знания английского языка и подобрать подходящий курс.

Пожалуйста, введите ваше имя:
"""
    
   
    await callback.message.answer(text, parse_mode="HTML")  
    await callback.answer()
    
@dp.callback_query(F.data == "show_errors")
async def handle_show_errors(callback: types.CallbackQuery, state: FSMContext):
    """Показ детальных ошибок"""
    data = await state.get_data()
    wrong_details = data.get("wrong_details", [])
    
    if not wrong_details:
        await callback.answer("У вас нет ошибок! 🎉")
        return
    
    errors_text = f"🔍 <b>Детальный анализ всех ошибок:</b>\n\n"
    
    for i, detail in enumerate(wrong_details, 1):
        errors_text += f"""<b>{i}. Вопрос {detail['number']}:</b>
{detail['question']}

❌ <b>Ваш ответ:</b> {detail['user_answer']}
✅ <b>Правильный ответ:</b> {detail['correct_answer']} - {detail['correct_option']}

{"─" * 30}

"""
    
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="◀️ Назад к результатам", callback_data="back_to_results"))
    
    await callback.message.edit_text(
        errors_text,
        reply_markup=builder.as_markup(),
        parse_mode="HTML"
    )
    await callback.answer()

@dp.callback_query(F.data == "back_to_results")
async def handle_back_to_results(callback: types.CallbackQuery, state: FSMContext):
    """Возврат к результатам"""
   
    await show_results(callback, state)

@dp.callback_query(F.data == "back_to_menu")
async def handle_back_to_menu(callback: types.CallbackQuery, state: FSMContext):
    """Возврат в главное меню"""
    await state.set_state(TestStates.menu)
    await send_welcome_message(callback, is_callback=True)
    await callback.answer()

@dp.callback_query(F.data == "admin_stats")
async def handle_admin_stats(callback: types.CallbackQuery, state: FSMContext):
    """Просмотр статистики тестов"""
    if not callback.from_user or callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа")
        return
    
    stats = load_statistics()
    
    if not stats:
        await callback.message.edit_text(
            "📊 <b>Статистика тестов</b>\n\nПока нет данных о прохождении тестов.",
            reply_markup=get_admin_menu_keyboard(),
            parse_mode="HTML"
        )
        await callback.answer()
        return
    

    total_tests = len(stats)
    levels_count = {}
    avg_scores = {}
    
    for stat in stats:
        level = stat['level']
        levels_count[level] = levels_count.get(level, 0) + 1
        if level not in avg_scores:
            avg_scores[level] = []
        avg_scores[level].append(stat['percentage'])
    
    stats_text = f"""
📊 <b>Статистика тестов</b>

📈 <b>Общая статистика:</b>
• Всего тестов пройдено: {total_tests}

📚 <b>По уровням:</b>
"""
    
    for level, count in levels_count.items():
        avg_score = sum(avg_scores[level]) / len(avg_scores[level])
        level_name = get_level_display_name(level)
        stats_text += f"• {level_name}: {count} тестов (средний балл: {avg_score:.1f}%)\n"
    
    stats_text += f"""

👥 <b>Последние 10 результатов:</b>
"""
    
    # Показываем последние 10 результатов
    recent_stats = sorted(stats, key=lambda x: x['timestamp'], reverse=True)[:10]
    
    for i, stat in enumerate(recent_stats, 1):
        username = stat.get('username', 'Не указан')
        name = stat.get('name', 'Не указано')
        level_name = get_level_display_name(stat['level'])
        percentage = stat['percentage']
        date = stat['date']
        
        stats_text += f"""
{i}. <b>{name}</b> (@{username})
   {level_name}: {stat['score']}/{stat['total']} ({percentage}%)
   {date}
"""
    
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="🔄 Обновить", callback_data="admin_stats"))
    builder.add(InlineKeyboardButton(text="◀️ Назад", callback_data="admin_menu"))
    builder.adjust(1)
    
    await callback.message.edit_text(
        stats_text,
        reply_markup=builder.as_markup(),
        parse_mode="HTML"
    )
    await callback.answer()

@dp.callback_query(F.data == "admin_export")
async def handle_admin_export(callback: types.CallbackQuery, state: FSMContext):
    """Экспорт данных в красивом JSON формате"""
    if not callback.from_user or callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа")
        return
    
    stats = load_statistics()
    
    if not stats:
        try:
            await callback.message.edit_text(
                "📄 Нет данных для экспорта.",
                reply_markup=get_admin_menu_keyboard(),
                parse_mode="HTML"
            )
        except:
            await callback.message.answer(
                "📄 Нет данных для экспорта.",
                reply_markup=get_admin_menu_keyboard(),
                parse_mode="HTML"
            )
        await callback.answer()
        return
    
    export_data = {
        "export_info": {
            "exported_at": datetime.now().isoformat(),
            "exported_by": callback.from_user.username or "admin",
            "total_records": len(stats),
            "school_name": "MyStep Language School"
        },
        "statistics_summary": {
            "total_tests": len(stats),
            "levels_distribution": {},
            "average_scores": {}
        },
        "test_results": []
    }
    

    level_counts = {}
    level_scores = {}
    
    for stat in stats:
        level = stat['level']
        level_name = get_level_display_name(level)
        
        level_counts[level_name] = level_counts.get(level_name, 0) + 1
        if level_name not in level_scores:
            level_scores[level_name] = []
        level_scores[level_name].append(stat['percentage'])
        
      
        export_data["test_results"].append({
            "id": len(export_data["test_results"]) + 1,
            "user_info": {
                "user_id": stat.get('user_id'),
                "username": stat.get('username', 'Не указан'),
                "name": stat.get('name', 'Не указано')
            },
            "test_details": {
                "level": stat['level'],
                "level_display": level_name,
                "score": stat['score'],
                "total_questions": stat['total'],
                "percentage": stat['percentage'],
                "result_interpretation": get_result_interpretation(stat['percentage'])
            },
            "timestamp": {
                "iso_format": stat['timestamp'],
                "readable": stat['date']
            }
        })
    

    export_data["statistics_summary"]["levels_distribution"] = level_counts
    
    for level_name, scores in level_scores.items():
        export_data["statistics_summary"]["average_scores"][level_name] = {
            "average": round(sum(scores) / len(scores), 2),
            "min": min(scores),
            "max": max(scores),
            "tests_count": len(scores)
        }
    
    export_filename = f"mystep_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(export_filename, 'w', encoding='utf-8') as f:
        json.dump(export_data, f, ensure_ascii=False, indent=2)
    

    document = FSInputFile(export_filename)
    await callback.message.answer_document(
        document=document,
        caption=f"📊 Экспорт данных MyStep\n📅 {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n📈 Всего записей: {len(stats)}"
    )
    

    os.remove(export_filename)
    
    await callback.answer("✅ JSON экспорт завершен")

@dp.callback_query(F.data == "admin_menu")
async def handle_admin_menu(callback: types.CallbackQuery, state: FSMContext):
    """Возврат в админ меню"""
    if not callback.from_user or callback.from_user.id not in ADMIN_IDS:
        await callback.answer("❌ Нет доступа")
        return
    
    await state.set_state(AdminStates.admin_menu)
    
    admin_text = """
🔧 <b>Админ-панель MyStep</b>

Добро пожаловать в панель администратора!

Доступные функции:
• Просмотр статистики тестов
• Экспорт данных пользователей
"""
    
    await callback.message.edit_text(
        admin_text,
        reply_markup=get_admin_menu_keyboard(),
        parse_mode="HTML"
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("test_"))
async def handle_test_level_selection(callback: types.CallbackQuery, state: FSMContext):
    """Обработка выбора уровня теста"""
    level = (callback.data or "").replace("test_", "")
    
    await state.update_data(
        level=level,
        current_question=0,
        answers=[],
        start_time=callback.message.date
    )
    await state.set_state(TestStates.testing)
    
    await send_question(callback, state)


@dp.callback_query(F.data.startswith("course_"))
async def handle_course_info(callback: types.CallbackQuery):
    """Обработка информации о курсах"""
    course_map = {
        "course_sat": ("📊 SAT", "1.500.000 UZS", "Подготовка к экзамену SAT для поступления в американские университеты. Комплексная подготовка по всем секциям."),
        "course_presat": ("📈 PRE-SAT", "1.500.000 UZS", "Подготовительный курс к SAT. Идеален для студентов, которым нужна дополнительная подготовка перед основным курсом SAT."),
        "course_dtm_law_ogp": ("⚖️ DTM (Lawyer) - ОГП", "850.000 UZS", "Подготовка к DTM по Общей теории права для поступления на юридические факультеты."),
        "course_dtm_law_history": ("📚 DTM (Lawyer) - История", "850.000 UZS", "Подготовка к DTM по Истории для поступления на юридические факультеты."),
        "course_dtm_med_bio": ("🧬 DTM (Medicine) - Биология", "850.000 UZS", "Подготовка к DTM по Биологии для поступления в медицинские университеты."),
        "course_dtm_med_chem": ("🧪 DTM (Medicine) - Химия", "850.000 UZS", "Подготовка к DTM по Химии для поступления в медицинские университеты."),
        "course_dtm_hum_rus": ("📝 DTM (Humanities) - Русский", "850.000 UZS", "Подготовка к DTM по Русскому языку и литературе для гуманитарных направлений."),
        "course_dtm_tech_phys": ("⚡ DTM (Technical) - Физика", "850.000 UZS", "Подготовка к DTM по Физике для технических специальностей."),
        "course_dtm_tech_math": ("🔢 DTM (Technical) - Математика", "850.000 UZS", "Подготовка к DTM по Математике для технических специальностей.")
    }
    
    course_info = course_map.get(callback.data)
    if not course_info:
        await callback.answer("Информация о курсе не найдена")
        return
    
    name, price, description = course_info
    
    text = f"""
{name}

💎 <b>Стоимость: {price}</b>

📖 <b>О курсе:</b>
{description}

🎯 <b>Что получите:</b>
• Профессиональную подготовку к экзамену
• Опытных преподавателей
• Актуальные материалы
• Индивидуальный подход


"""
    
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="◀️ Назад к курсам", callback_data="other_courses"))
    
    await callback.message.edit_text(
        text,
        reply_markup=builder.as_markup(),
        parse_mode="HTML"
    )
    await callback.answer()

async def send_question(callback: types.CallbackQuery, state: FSMContext):
    """Отправка вопроса пользователю"""
    data = await state.get_data()
    level = data["level"]
    question_num = data["current_question"]
    
    if question_num >= len(test_data["levels"][level]["questions"]):
        await show_results(callback, state)
        return
    
    question_data = test_data["levels"][level]["questions"][question_num]
    
    text = f"""
<b>Вопрос {question_num + 1}/30</b>
<b>Уровень:</b> {test_data["levels"][level]["name"]}

{question_data["question"]}

<b>a)</b> {question_data["options"][0]}
<b>b)</b> {question_data["options"][1]}
<b>c)</b> {question_data["options"][2]}
"""
    

    try:
        await callback.message.edit_text(
            text,
            reply_markup=get_answer_keyboard(question_data["id"]),
            parse_mode="HTML"
        )
    except Exception as e:
        logger.error(f"Ошибка редактирования сообщения: {e}")
        await callback.message.answer(
            text,
            reply_markup=get_answer_keyboard(question_data["id"]),
            parse_mode="HTML"
        )
    await callback.answer()

@dp.callback_query(F.data.startswith("answer_"))
async def handle_answer(callback: types.CallbackQuery, state: FSMContext):
    """Обработка ответа на вопрос"""
    current_state = await state.get_state()
    if current_state != TestStates.testing:
        await callback.answer()
        return
    

    parts = (callback.data or "").split("_")
    if len(parts) < 3:
        await callback.answer("Ошибка обработки ответа")
        return
    answer_index = int(parts[2])

    data = await state.get_data()
    data["answers"].append(answer_index)
    data["current_question"] += 1
    await state.update_data(**data)
    
    await send_question(callback, state)

async def show_results(callback: types.CallbackQuery, state: FSMContext):
    """Показ результатов теста"""
    data = await state.get_data()
    level = data["level"]
    user_answers = data["answers"]
    questions = test_data["levels"][level]["questions"]
    
  
    correct_count = 0
    wrong_details = []
    
    for i, user_answer in enumerate(user_answers):
        if i < len(questions):
            question = questions[i]
            correct_answer = question["correct"]
            if user_answer == correct_answer:
                correct_count += 1
            else:
                wrong_details.append({
                    'number': i + 1,
                    'question': question["question"][:50] + "...",
                    'user_answer': chr(65 + user_answer),  # A, B, C
                    'correct_answer': chr(65 + correct_answer),
                    'correct_option': question["options"][correct_answer]
                })
    
    total_questions = len(questions)
    percentage = round((correct_count / total_questions) * 100)
    

    recommended_level = get_recommended_level(level, correct_count, total_questions)
    
   
    name = data.get("name", "Пользователь")
    
    results_text = f"""
🎉 <b>Результаты теста завершены!</b>

👤 <b>{name}</b>, ваш результат: <b>{correct_count}/{total_questions}</b> ({percentage}%)

📊 <b>Анализ результатов:</b>
✅ Правильных ответов: {correct_count}
❌ Неправильных ответов: {total_questions - correct_count}

📝 <b>Интерпретация результата:</b>
"""
    
    if percentage >= 80:
        results_text += f"🏆 Отличный результат! Вы хорошо знаете уровень {test_data['levels'][level]['name']}."
    elif percentage >= 60:
        results_text += f"👍 Хороший результат! Ваш уровень соответствует {test_data['levels'][level]['name']}."
    else:
        results_text += f"📚 Рекомендуем повторить материал уровня {test_data['levels'][level]['name']}."
    

    if wrong_details:
        results_text += f"\n\n🔍 <b>Детальный анализ ошибок:</b>\n"
        for detail in wrong_details[:5]:  
            results_text += f"""
❌ <b>Вопрос {detail['number']}:</b> {detail['question']}
   Ваш ответ: <b>{detail['user_answer']}</b> | Правильно: <b>{detail['correct_answer']}</b>
   Правильный вариант: {detail['correct_option'][:30]}...
"""
        
        if len(wrong_details) > 5:
            results_text += f"\n... и еще {len(wrong_details) - 5} ошибок"
    
    results_text += f"""

🎯 <b>Рекомендуемый уровень для изучения:</b> {get_level_display_name(recommended_level)}

💡 <b>Рекомендации для улучшения:</b>
"""
    
    if percentage < 50:
        results_text += "• Начните с основ грамматики\n• Расширяйте словарный запас\n• Практикуйте чтение простых текстов"
    elif percentage < 70:
        results_text += "• Уделите внимание сложным временам\n• Изучайте идиомы и фразовые глаголы\n• Больше слушайте аудио на английском"
    else:
        results_text += "• Практикуйте сложные грамматические конструкции\n• Читайте академические тексты\n• Готовьтесь к международным экзаменам"
    
    results_text += f"""

🎓 <b>Готовы начать обучение?</b>
Свяжитесь с нами для записи на подходящий курс!

📞 <b>Свяжитесь с нами:</b>
• Телефон: +998 99 713 50 05
• Telegram: @mystep_admin
"""
    
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="📊 Посмотреть ошибки", callback_data="show_errors"))
    builder.add(InlineKeyboardButton(text="◀️ Назад в меню", callback_data="back_to_menu"))
    builder.adjust(1)

    user_id = callback.from_user.id
    username = callback.from_user.username or "Не указан"
    add_test_result(user_id, username, name, level, correct_count, total_questions, percentage)
    
   
    await state.update_data(wrong_details=wrong_details)
    await state.set_state(TestStates.results)
    
    await callback.message.edit_text(
        results_text,
        reply_markup=builder.as_markup(),
        parse_mode="HTML"
    )
    await callback.answer()

def get_recommended_level(current_level: str, score: int, total: int) -> str:
    """Определение рекомендуемого уровня на основе результатов"""
    percentage = (score / total) * 100
    level_names = ['beginner', 'elementary', 'preintermediate', 'intermediate', 'upperintermediate', 'advanced']
    
    try:
        current_index = level_names.index(current_level)
    except ValueError:
        return current_level
    
    if percentage >= 80 and current_index < len(level_names) - 1:
      
        return level_names[current_index + 1]
    elif percentage >= 60:
   
        return current_level
    elif current_index > 0:
       
        return level_names[current_index - 1]
    else:
       
        return current_level

def get_level_display_name(level: str) -> str:
    """Получение отображаемого имени уровня"""
    if level in test_data["levels"]:
        return test_data["levels"][level]["name"]
    return level

@dp.message(TestStates.waiting_name)
async def handle_name_input(message: types.Message, state: FSMContext):
    """Обработчик ввода имени"""
    name = (message.text or "").strip()
    await state.update_data(name=name, message_id=message.message_id + 1)
    await state.set_state(TestStates.level_selection)
    
    text = f"""
Приятно познакомиться, <b>{name}</b>! 

Теперь выберите уровень для тестирования. Если вы не уверены в своем уровне, рекомендуем начать с Beginner или Elementary:
"""
    
    
    try:
        await message.delete()
    except:
        pass
    

    try:
       
        await bot.edit_message_text(
            chat_id=message.chat.id,
            message_id=message.message_id - 1,
            text=text,
            reply_markup=get_level_selection_keyboard(),
            parse_mode="HTML"
        )
    except:
       
        await message.answer(
            text,
            reply_markup=get_level_selection_keyboard(),
            parse_mode="HTML"
        )

@dp.message()
async def handle_other_messages(message: types.Message):
    """Обработчик остальных сообщений"""
    await message.answer(
        "Используйте кнопки меню для навигации или введите /start для перезапуска бота.",
        reply_markup=get_main_menu_keyboard()
    )

async def main():
    """Основная функция запуска бота"""
    logger.info("Бот запущен!")
    

    await dp.start_polling(bot)

if __name__ == '__main__':
    asyncio.run(main())
