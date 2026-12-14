def decor(func):
    def wrapper():
        print("=" * 30)
        func()
        print("=" * 30)
    return wrapper

@decor
def show_welcome():
    print("СИСТЕМА ЗАКАЗА КАФЕ")

@decor
def show_auth_menu():
    print("1 - Вход\n2 - Регистрация\n0 - Выход")

@decor
def show_admin_menu():
    print("АДМИНИСТРАТОР\n"
          "1 - Заказы\n"
          "2 - Склад\n"
          "3 - Пополнить склад\n"
          "4 - Стоп-лист\n"
          "5 - Новое блюдо\n"
          "0 - Выход")

def show_message(text):
    print(f"[ИНФО] {text}")

def show_error(text):
    print(f"[ОШИБКА] {text}")

def ask_input(prompt):
    return input(f"{prompt}: ").strip()

def show_categories(categories):
    print("\n--- РАЗДЕЛЫ МЕНЮ ---")
    for idx, cat in enumerate(categories, 1):
        print(f"{idx} - {cat}")
    print("0 - К оплате")

def show_dishes(category_name, dishes):
    print(f"\n--- {category_name} ---")
    for num, info in dishes.items():
        ings = ", ".join(info[2])
        print(f"{num} - {info[0]} | {info[1]} руб. ({ings})")

def show_sizes(sizes_dict):
    print("\nВыберите размер порции:")
    for key, val in sizes_dict.items():
        print(f"{key} - {val[0]} (цена x{val[1]})")

def show_sbp_qr(amount, matrix):
    print(f"\n--- ОПЛАТА СБП: {amount} руб. ---")
    for row in matrix:
        print("".join("##" if cell == 1 else "  " for cell in row))
    print()

def show_receipt(order):
    print("\n--- ЧЕК ---")
    print(f"Гость: {order['Имя']} ({order['Возраст']} лет), Столик №{order['Столик']}")
    print(f"Основное: {order['Заказ']}")
    print(f"Детское: {order['Детское']}")
    print(f"Итого: {order['Итого']} руб.")

def show_orders_list(orders):
    if not orders:
        show_message("Список заказов пуст")
        return
    print("\n--- АКТИВНЫЕ ЗАКАЗЫ ---")
    for o in orders:
        print(f"Стол №{o['Столик']} | {o['Имя']} ({o['Возраст']}) | {o['Заказ']} | Детское: {o['Детское']} | {o['Итого']} руб.")

def show_stock(stock):
    print("\n--- СКЛАД ПРОДУКТОВ ---")
    for ing in sorted(stock.keys()):
        qty = stock[ing]
        mark = " [ЗАКОНЧИЛОСЬ]" if qty == 0 else (" [МАЛО]" if qty <= 2 else "")
        print(f" - {ing}: {qty} шт.{mark}")

def show_missing_dishes(missing):
    print("\n--- СТОП-ЛИСТ ---")
    if not missing:
        show_message("Все блюда доступны")
        return
    for sec, dish in missing:
        print(f"[НЕТ В НАЛИЧИИ] {sec}: {dish}")
