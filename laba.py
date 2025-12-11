import telebot
import requests

userData = {}
currentode = {} 

a = telebot.TeleBot("8261127240:AAGoIzNlAONr-TcMmj2r0sDIqqDFxNY5JPQ")

keyboardTest = telebot.types.ReplyKeyboardMarkup(True)
keyboardTest.row("Вывод ссылок", "Режим ГС", "Диалог с ботом")
keyboardTest.row("убрать клавиатуру", "Режим АПИ")

keyboardNew = telebot.types.ReplyKeyboardMarkup(True)
keyboardNew.row("Статьи об ИИ🤓", "Статьи о компьютерах💻", "Статьи о ОС💿")
keyboardNew.row("Вернуться назад")

keyboardDialogCancel = telebot.types.ReplyKeyboardMarkup(True)
keyboardDialogCancel.row("Отмена диалога c ботом")

keyboardVoiceCancel = telebot.types.ReplyKeyboardMarkup(True)
keyboardVoiceCancel.row("Отмена голосового режима")

keyboard_remove = telebot.types.ReplyKeyboardRemove()

@a.message_handler(commands = ['start'])
def startWork(message):
    tid = message.chat.id
    currentode[tid] = None 
    a.send_message(tid, "Добро пожаловать", reply_markup = keyboardTest)

def ask_age(message):
    chatId = message.chat.id
    userName = message.text

    if chatId not in userData:
        a.send_message(chatId, "Диалог с ботом был прерван или перезапущен. Пожалуйста, начните заново, нажав 'Диалог с ботом'.", reply_markup = keyboardTest)
        return

    if userName == "Отмена диалога c ботом":
        a.send_message(chatId, "Диалог с ботом отменен.", reply_markup = keyboardTest)
        del userData[chatId]
        return
    
    if message.content_type != 'text':
        msg = a.send_message(chatId, 'Кажется, это не имя. Пожалуйста, введите ваше имя текстом или нажмите "Отмена диалога c ботом".', reply_markup = keyboardDialogCancel)
        a.register_next_step_handler(msg, ask_age)
        return

    userData[chatId]['name'] = userName
    
    msg = a.send_message(chatId, f"Бот: Очень приятно, {userName}! Сколько тебе лет?", reply_markup = keyboardDialogCancel)
    a.register_next_step_handler(msg, finish_dialog)

def finish_dialog(message):
    chatId = message.chat.id
    user_age_str = message.text

    if chatId not in userData:
        a.send_message(chatId, "Диалог с ботом был прерван. Пожалуйста, начните заново, нажав 'Диалог с ботом'.", reply_markup = keyboardTest)
        return

    if user_age_str == "Отмена диалога c ботом":
        a.send_message(chatId, "Диалог с ботом отменен.", reply_markup = keyboardTest)
        del userData[chatId]
        return

    try:
        user_age = int(user_age_str)
        userData[chatId]['age'] = user_age
        userName = userData[chatId]['name']

        response = f"Бот: Отлично! Значит, тебя зовут {userName}, и тебе {user_age} лет.\n Диалог окончен."
        
        a.send_message(chatId, response, parse_mode = "Markdown", reply_markup = keyboardTest)
        del userData[chatId]

    except ValueError:
        msg = a.send_message(chatId, "Бот: Это не похоже на возраст. Пожалуйста, введите число или нажмите 'Отмена диалога c ботом'.", reply_markup = keyboardDialogCancel)
        a.register_next_step_handler(msg, finish_dialog)

@a.message_handler(content_types = ['text'])
def sendYourMessage(message):
    mid = message.chat.id
    userText = message.text
    
    if mid in currentode and currentode[mid] == "Режим АПИ":
        if userText == "Отмена":
            currentode[mid] = None
            a.send_message(mid, "Режим Режим АПИ отменен.", reply_markup = keyboardTest)
            return
        
        try:
            response = requests.get(userText)
            if response.status_code == 200:
                data = response.json()
                a.send_message(mid, f"Ответ от API:\n```json\n{data}\n```", parse_mode="Markdown")
            else:
                a.send_message(mid, f"Ошибка при обращении к API. Статус код: {response.status_code}")
        except requests.exceptions.RequestException as e:
            a.send_message(mid, f"Ошибка сети при запросе к API: {e}")
        except ValueError:
            a.send_message(mid, "Получен невалидный JSON ответ")
        
        currentode[mid] = None
        a.send_message(mid, "Режим Режим АПИ завершен.", reply_markup = keyboardTest)
        return

    if userText == "Диалог с ботом":
        userData[mid] = {'name': None, 'age': None}
        msg = a.send_message(mid, "Бот: Привет! Как тебя зовут?", reply_markup = keyboardDialogCancel)
        a.register_next_step_handler(msg, ask_age)
        return

    elif userText == "Вывод ссылок":
        a.send_message(mid, "Открыт режим диалога. Вот новая клавиатура.", reply_markup = keyboardNew)
  
    elif userText == "Вернуться назад":
        a.send_message(mid, "Возвращаемся в основное меню.", reply_markup = keyboardTest)

    elif userText == "Статьи о компьютерах💻":
        a.send_message(mid, "СТАТЬИ О КОМПЬЮТЕРАХ💻:")
        a.send_message(mid, "1) Компьютер: что такое, основные понятия и принципы работы \n https://skyeng.ru/magazine/wiki/it-industriya/chto-takoe-kompiuter/")
        a.send_message(mid, "2) Компьютер — Википедия \n https://ru.wikipedia.org/wiki/Компьютер")
        a.send_message(mid, "3) Чем отличается дешевая оперативная память от дорогой \n https://hyperpc.ru/blog/service/difference-between-cheap-expensive-ram")

    elif userText == "Статьи об ИИ🤓":
        a.send_message(mid, "Статьи об искусственном интеллекте🤓:")
        a.send_message(mid, "1) AI, ANN и иные формы искусственного разума \n https://habr.com/ru/hubs/artificial_intelligence/articles/")
        a.send_message(mid, "2) Черный ящик или автоматический научный прогресс: Что нас ждет в эпоху ИИ? \n https://rg.ru/2025/12/10/chernyj-iashchik-ili-avtomaticheskij-nauchnyj-progress-chto-nas-zhdet-v-epohu-ii.html")
        a.send_message(mid, "3) Роевой интеллект и его наиболее распространённые методы реализации \n https://moluch.ru/archive/138/38900")

    elif userText == "Статьи о ОС💿":
        a.send_message(mid, "Статьи про ОС💿:")
        a.send_message(mid, "1) Основы операционных систем \n https://habr.com/ru/companies/otus/articles/728394/")
        a.send_message(mid, "2) Понимание операционной системы как программы \n https://skyeng.ru/it-industry/it/chto-takoye-operatsionnaya-sistema-i-eyo-rol-v-pk/")
        a.send_message(mid, "3) Что такое операционная система, для чего она нужна, и самые популярные ОС \n https://trends.rbc.ru/trends/industry/67a0b8549a794784a5330840")

    elif userText == "Режим ГС":
        currentode[mid] = "Режим ГС"
        a.send_message(mid, "Режим голосовых сообщений активирован. Теперь я буду реагировать только на голосовые сообщения. Чтобы выйти из режима, нажмите любую другую кнопку.", reply_markup = keyboardVoiceCancel)

    elif userText == "убрать клавиатуру": 
        a.send_message(mid, "Клавиатура убрана.", reply_markup = keyboard_remove)

    elif userText == "Отмена голосового режима":
      currentode[mid] = None
      a.send_message(mid, "Вы вышли из голосового режима", reply_markup = keyboardTest)

    elif userText == "Режим АПИ":
        currentode[mid] = "Режим АПИ"
        keyboard_api = telebot.types.ReplyKeyboardMarkup(True)
        keyboard_api.row("Отмена")
        a.send_message(mid, "Введите URL API для запроса или нажмите 'Отмена':", reply_markup = keyboard_api)
    
    elif userText == "Верни":
        currentode[mid] = None
        a.send_message(mid, "Вот твоя клавиатура", reply_markup = keyboardTest)

    else:
        if mid in currentode and currentode[mid] == "Режим ГС":
            return
        else:
            currentode[mid] = None
            a.send_message(mid, "я не понял, повторите")

@a.message_handler(content_types = ['voice'])
def handleVoiceMessage(message):
    mid = message.chat.id
    duration = message.voice.duration
    
    if mid in currentode and currentode[mid] == "Режим ГС":
        a.send_message(mid, f"Это голосовое? Прикольно \n Оно длится {duration} секунд")
    else:
        a.send_message(mid, "Я сейчас не в режиме голосовых сообщений. Нажмите кнопку 'Режим ГС' для активации режима.")

a.polling()