import json
import os
import random

USERS_FILE = "users.json"
ORDERS_FILE = "orders.json"
INGREDIENTS_FILE = "ingredients.json"
MENU_FILE = "menu.json"

ADMIN_PASS = "1234"
MAX_TABLES = 20

SIZES = {
    "1": ("S (Стандарт)", 1.0, 1),
    "2": ("M (Средний)", 1.3, 1),
    "3": ("L (Большой)", 1.6, 2)
}

DEFAULT_MENU = {
    "Пиццы": {
        "1": ["Пепперони", 379, ["Тесто для пиццы", "Томатный соус", "Сыр Моцарелла", "Колбаса Пепперони"]],
        "2": ["Гавайская", 399, ["Тесто для пиццы", "Томатный соус", "Сыр Моцарелла", "Куриное филе", "Ананасы"]],
        "3": ["Маргарита", 349, ["Тесто для пиццы", "Томатный соус", "Сыр Моцарелла", "Томаты"]],
        "4": ["Четыре сыра", 459, ["Тесто для пиццы", "Сливочный соус", "Сыр Моцарелла", "Сыр Дорблю", "Сыр Пармезан"]],
        "5": ["Мясная", 499, ["Тесто для пиццы", "Томатный соус", "Сыр Моцарелла", "Колбаса Пепперони", "Бекон", "Говядина"]],
        "6": ["Барбекю", 479, ["Тесто для пиццы", "Соус BBQ", "Сыр Моцарелла", "Куриное филе", "Бекон"]],
        "7": ["Грибная с ветчиной", 419, ["Тесто для пиццы", "Сливочный соус", "Сыр Моцарелла", "Ветчина", "Шампиньоны"]],
        "8": ["Дьябло острая", 469, ["Тесто для пиццы", "Томатный соус", "Сыр Моцарелла", "Колбаса Пепперони", "Перец халапеньо"]]
    },
    "Бургеры": {
        "1": ["Чизбургер классический", 290, ["Булочка для бургера", "Котлета говяжья", "Сыр Чеддер", "Томаты", "Соус бургерный"]],
        "2": ["Двойной бифбургер", 420, ["Булочка для бургера", "Котлета говяжья", "Котлета говяжья", "Сыр Чеддер", "Соус бургерный"]],
        "3": ["Чикенбургер", 270, ["Булочка для бургера", "Котлета куриная", "Лист салата", "Соус бургерный"]],
        "4": ["Бургер с беконом и BBQ", 380, ["Булочка для бургера", "Котлета говяжья", "Бекон", "Сыр Чеддер", "Соус BBQ"]],
        "5": ["Грибной бургер", 350, ["Булочка для бургера", "Котлета говяжья", "Шампиньоны", "Сыр Чеддер", "Сливочный соус"]],
        "6": ["Острый мексиканский бургер", 370, ["Булочка для бургера", "Котлета говяжья", "Перец халапеньо", "Томаты", "Соус BBQ"]]
    },
    "Воки": {
        "1": ["Удон с курицей и овощами", 330, ["Лапша Удон", "Куриное филе", "Овощной микс", "Соус Терияки"]],
        "2": ["Соба с говядиной в соусе терияки", 390, ["Лапша Соба", "Говядина", "Овощной микс", "Соус Терияки"]],
        "3": ["Фунчоза с креветками", 440, ["Лапша Фунчоза", "Креветки", "Овощной микс", "Соус Терияки"]],
        "4": ["Рис с овощами и яйцом", 260, ["Рис", "Овощной микс", "Яйцо куриное", "Соевый соус"]],
        "5": ["Удон со свининой и грибами", 360, ["Лапша Удон", "Бекон", "Шампиньоны", "Соус Терияки"]],
        "6": ["Рис с курицей и ананасами", 340, ["Рис", "Куриное филе", "Ананасы", "Соус Терияки"]]
    },
    "Выпечка": {
        "1": ["Круассан с шоколадом", 140, ["Слоеное тесто", "Шоколад"]],
        "2": ["Синнабон с корицей", 190, ["Сдобное тесто", "Корица", "Сливочный крем"]],
        "3": ["Слойка с яблоком", 110, ["Слоеное тесто", "Яблоки"]],
        "4": ["Хачапури по-аджарски", 320, ["Сдобное тесто", "Сыр Сулугуни", "Яйцо куриное"]],
        "5": ["Слойка с вишней", 120, ["Слоеное тесто", "Вишня"]],
        "6": ["Пирожок с мясом", 130, ["Сдобное тесто", "Говядина"]]
    },
    "Напитки": {
        "1": ["Кола 0.5 л", 120, ["Кола (бутылка)"]],
        "2": ["Капучино", 170, ["Зерновой кофе", "Молоко"]],
        "3": ["Чай черный/зеленый", 100, ["Чайный пакетик"]],
        "4": ["Морс ягодный", 130, ["Морс ягодный (порция)"]],
        "5": ["Вода без газа", 80, ["Вода (бутылка)"]],
        "6": ["Латте карамельный", 190, ["Зерновой кофе", "Молоко", "Сироп карамельный"]],
        "7": ["Какао с маршмеллоу", 180, ["Какао порошок", "Молоко"]]
    },
    "Детское меню": {
        "1": ["Картошка фри", 150, ["Картофель фри (заготовка)", "Масло фритюрное"]],
        "2": ["Яблочный сок", 90, ["Яблочный сок (пакет)"]],
        "3": ["Mini-пицца", 250, ["Тесто для мини-пиццы", "Томатный соус", "Сыр Моцарелла"]],
        "4": ["Наггетсы", 180, ["Куриные наггетсы (заготовка)", "Масло фритюрное"]],
        "5": ["Молочный коктейль", 160, ["Молоко", "Мороженое"]],
        "6": ["Сырные палочки", 190, ["Сыр Моцарелла", "Масло фритюрное"]]
    }
}

def load_json(filename, default_data):
    if not os.path.exists(filename) or os.path.getsize(filename) == 0:
        save_json(filename, default_data)
        return default_data
    with open(filename, "r", encoding="utf-8") as file:
        return json.load(file)

def save_json(filename, data):
    with open(filename, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=4)

def get_menu():
    return load_json(MENU_FILE, DEFAULT_MENU)

def get_stock():
    menu_data = get_menu()
    stock = load_json(INGREDIENTS_FILE, {})
    changed = False
    for category in menu_data.values():
        for dish_info in category.values():
            for ing in dish_info[2]:
                if ing not in stock:
                    stock[ing] = 15
                    changed = True
    if changed:
        save_json(INGREDIENTS_FILE, stock)
    return stock

def save_stock(stock):
    save_json(INGREDIENTS_FILE, stock)

def check_ingredients(ingredients_list, stock, multiplier=1):
    for ing in ingredients_list:
        needed = ingredients_list.count(ing) * multiplier
        if stock.get(ing, 0) < needed:
            return False
    return True

def spend_ingredients(ingredients_list, stock, multiplier=1):
    for ing in ingredients_list:
        stock[ing] -= multiplier

def register_user(username, password):
    users = load_json(USERS_FILE, {})
    if username == "" or username.lower() == "admin":
        return False, "Этот логин нельзя занять"
    if username in users:
        return False, "Такой пользователь уже существует"
    if password == "":
        return False, "Пароль не может быть пустым"
    users[username] = password
    save_json(USERS_FILE, users)
    return True, f"Аккаунт {username} создан"

def login_user(username, password):
    if username.lower() == "admin":
        if password == ADMIN_PASS:
            return True, "admin", "Вы вошли как администратор"
        return False, None, "Неверный пароль администратора"
    users = load_json(USERS_FILE, {})
    if username not in users:
        return False, None, "Пользователь не найден"
    if users[username] == password:
        return True, username, f"Привет, {username}!"
    return False, None, "Неверный пароль"

def is_table_busy(table):
    orders = load_json(ORDERS_FILE, [])
    for order in orders:
        if str(order.get("Столик")) == str(table):
            return True
    return False

def get_available_dishes(category_name, stock):
    menu_data = get_menu()
    items = menu_data.get(category_name, {})
    available = {}
    for num, info in items.items():
        if check_ingredients(info[2], stock, 1):
            available[num] = info
    return available

def generate_sbp_matrix(size=15):
    matrix = []
    for r in range(size):
        row = []
        for c in range(size):
            row.append(random.choice([0, 1]))
        matrix.append(row)

    corners = [(0, 0), (0, size - 5), (size - 5, 0)]
    for start_r, start_c in corners:
        for r in range(5):
            for c in range(5):
                if r == 0 or r == 4 or c == 0 or c == 4 or (r == 2 and c == 2):
                    matrix[start_r + r][start_c + c] = 1
                else:
                    matrix[start_r + r][start_c + c] = 0
    return matrix

def create_order(name, age, table, main_dishes, kids_dishes, total_price, stock):
    save_stock(stock)
    orders = load_json(ORDERS_FILE, [])

    if len(main_dishes) > 0:
        main_str = ", ".join(main_dishes)
    else:
        main_str = "Ничего не выбрано"

    if len(kids_dishes) > 0:
        kids_str = ", ".join(kids_dishes)
    else:
        kids_str = "Нет"

    new_order = {
        "Имя": name,
        "Возраст": age,
        "Столик": table,
        "Заказ": main_str,
        "Детское": kids_str,
        "Итого": total_price
    }
    orders.append(new_order)
    save_json(ORDERS_FILE, orders)
    return new_order

def get_all_orders():
    return load_json(ORDERS_FILE, [])

def delete_orders(target):
    if target.lower() == "все":
        save_json(ORDERS_FILE, [])
        return "Все заказы удалены"
    orders = load_json(ORDERS_FILE, [])
    remaining_orders = []
    for order in orders:
        if str(order.get("Столик")) != target:
            remaining_orders.append(order)
    save_json(ORDERS_FILE, remaining_orders)
    return f"Заказы для столика №{target} удалены"

def restock_all():
    stock = get_stock()
    for ing in stock:
        stock[ing] += 10
    save_stock(stock)
    return "Все ингредиенты пополнены на +10 шт."

def restock_single(ing_name, qty):
    stock = get_stock()
    stock[ing_name] = stock.get(ing_name, 0) + qty
    save_stock(stock)
    return f"Добавлено: {ing_name} (+{qty} шт.)"

def get_out_of_stock_dishes():
    menu_data = get_menu()
    stock = get_stock()
    missing = []
    for sec_name, items in menu_data.items():
        for dish_info in items.values():
            if not check_ingredients(dish_info[2], stock, 1):
                missing.append((sec_name, dish_info[0]))
    return missing

def add_dish_to_menu(section, dish_name, price, ingredients, new_stock):
    menu_data = get_menu()
    stock = get_stock()

    if section not in menu_data:
        menu_data[section] = {}

    for ing, qty in new_stock.items():
        stock[ing] = qty

    max_num = 0
    for key in menu_data[section].keys():
        if key.isdigit() and int(key) > max_num:
            max_num = int(key)
    next_num = str(max_num + 1)

    menu_data[section][next_num] = [dish_name, price, ingredients]
    save_json(MENU_FILE, menu_data)
    save_stock(stock)
    return f"Блюдо '{dish_name}' добавлено в раздел '{section}'"
