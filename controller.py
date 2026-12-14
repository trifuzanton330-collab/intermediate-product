import model
import view

def ask_yes_no(prompt):
    while True:
        ans = view.ask_input(f"{prompt} (да/нет)").lower()
        if ans == "да" or ans == "нет":
            return ans
        view.show_error("Напишите только 'да' или 'нет'")

def choose_portion_size(dish_name):
    view.show_sizes(model.SIZES)
    while True:
        size_choice = view.ask_input(f"Размер для '{dish_name}' (1, 2 или 3)")
        if size_choice in model.SIZES:
            return model.SIZES[size_choice]
        view.show_error("Выберите 1 (S), 2 (M) или 3 (L)")

def handle_select_category(category_name, stock):
    available = model.get_available_dishes(category_name, stock)
    if len(available) == 0:
        view.show_error(f"В разделе '{category_name}' закончились продукты")
        return [], 0

    view.show_dishes(category_name, available)

    while True:
        raw_input = view.ask_input("Введите номера блюд через пробел (или Enter для пропуска)")
        if raw_input == "":
            return [], 0

        raw_choices = raw_input.split()
        has_error = False
        for ch in raw_choices:
            if not ch.isdigit() or ch not in available:
                view.show_error(f"Позиции '{ch}' нет в списке. Введите номера цифрами")
                has_error = True
                break

        if has_error:
            continue

        chosen_dishes = []
        total = 0
        for ch in raw_choices:
            dish_name = available[ch][0]
            base_price = available[ch][1]
            ings = available[ch][2]

            size_label, price_mult, stock_mult = choose_portion_size(dish_name)
            final_price = int(round(base_price * price_mult))

            if model.check_ingredients(ings, stock, stock_mult):
                chosen_dishes.append(f"{dish_name} [{size_label}]")
                total += final_price
                model.spend_ingredients(ings, stock, stock_mult)
                view.show_message(f"Добавлено: {dish_name} ({size_label}) — {final_price} руб.")
            else:
                view.show_error(f"На '{dish_name}' размера {size_label} не хватает продуктов на складе")
        return chosen_dishes, total

def handle_customer(username):
    while True:
        table = view.ask_input(f"Введите номер столика (от 1 до {model.MAX_TABLES})")
        if not table.isdigit():
            view.show_error("Номер столика должен состоять только из цифр")
            continue
        table_num = int(table)
        if table_num < 1 or table_num > model.MAX_TABLES:
            view.show_error(f"В кафе есть столики только с 1 по {model.MAX_TABLES}")
            continue
        if model.is_table_busy(table):
            view.show_error("Этот столик уже занят")
            continue
        break

    while True:
        age_str = view.ask_input("Сколько вам лет?")
        if not age_str.isdigit():
            view.show_error("Возраст нужно ввести цифрами без букв")
            continue
        age = int(age_str)
        if age < 7:
            view.show_error("Делать заказы самостоятельно можно с 7 лет. Позовите взрослых")
            return
        elif age > 110:
            view.show_error("Введите реальный возраст (от 7 до 110 лет)")
        else:
            break

    is_alone = ask_yes_no("Вы пришли один/одна?")
    stock = model.get_stock()
    menu_data = model.get_menu()

    main_chosen = []
    kids_chosen = []
    total_price = 0

    if age < 12:
        view.show_message("Вам еще нет 12 лет, поэтому открыто только Детское меню")
        dishes, cost = handle_select_category("Детское меню", stock)
        kids_chosen.extend(dishes)
        total_price += cost

        if is_alone == "нет":
            more = ask_yes_no("Заказать еще из детского меню для друзей?")
            if more == "да":
                dishes, cost = handle_select_category("Детское меню", stock)
                kids_chosen.extend(dishes)
                total_price += cost
    else:
        if is_alone == "нет":
            need_kids = ask_yes_no("С вами есть дети до 12 лет? Открыть детское меню?")
            if need_kids == "да":
                dishes, cost = handle_select_category("Детское меню", stock)
                kids_chosen.extend(dishes)
                total_price += cost

        adult_cats = []
        for cat in menu_data.keys():
            if cat != "Детское меню":
                adult_cats.append(cat)

        while True:
            view.show_categories(adult_cats)
            cat_choice = view.ask_input("Выберите номер раздела")
            if cat_choice == "0":
                break
            elif not cat_choice.isdigit():
                view.show_error("Номер раздела нужно ввести цифрой")
            elif 1 <= int(cat_choice) <= len(adult_cats):
                selected_cat = adult_cats[int(cat_choice) - 1]
                dishes, cost = handle_select_category(selected_cat, stock)
                main_chosen.extend(dishes)
                total_price += cost
            else:
                view.show_error("Такого раздела нет")

    if total_price == 0:
        view.show_message("Вы ничего не выбрали. Заказ отменен")
        return

    qr_matrix = model.generate_sbp_matrix()
    view.show_sbp_qr(total_price, qr_matrix)

    while True:
        pay_ans = view.ask_input("Вы перевели средства? (да/отмена)").lower()
        if pay_ans == "да":
            break
        elif pay_ans == "отмена":
            view.show_error("Оплата отменена")
            return
        else:
            view.show_error("Напишите 'да' или 'отмена'")

    order = model.create_order(username, age, table, main_chosen, kids_chosen, total_price, stock)
    view.show_message("Оплата прошла успешно! Заказ отправлен на кухню")
    view.show_receipt(order)

def handle_add_dish():
    menu_data = model.get_menu()
    stock = model.get_stock()
    sections = list(menu_data.keys())

    for i in range(len(sections)):
        print(f"{i + 1} - {sections[i]}")

    sec_choice = view.ask_input("Выберите номер раздела или напишите новый")
    if sec_choice.isdigit() and 1 <= int(sec_choice) <= len(sections):
        target_section = sections[int(sec_choice) - 1]
    elif sec_choice != "" and not sec_choice.isdigit():
        target_section = sec_choice
    else:
        view.show_error("Некорректный выбор раздела")
        return

    dish_name = view.ask_input("Название блюда")
    if dish_name == "" or dish_name.isdigit():
        view.show_error("Название блюда должно содержать буквы")
        return

    price_str = view.ask_input("Цена в рублях (для размера S)")
    if not price_str.isdigit() or int(price_str) <= 0:
        view.show_error("Цена должна быть положительным числом")
        return

    view.show_message(f"Ингредиенты на складе: {', '.join(sorted(stock.keys()))}")
    raw_ings = view.ask_input("Напишите ингредиенты через запятую")
    ingredients = []
    for item in raw_ings.split(","):
        clean_item = item.strip()
        if clean_item != "" and not clean_item.isdigit():
            ingredients.append(clean_item)

    if len(ingredients) == 0:
        view.show_error("Нужен хотя бы один корректный ингредиент")
        return

    new_stock = {}
    for ing in ingredients:
        if ing not in stock:
            while True:
                qty_str = view.ask_input(f"Сколько штук '{ing}' положить на склад?")
                if qty_str.isdigit() and int(qty_str) > 0:
                    new_stock[ing] = int(qty_str)
                    break
                view.show_error("Введите положительное число")

    msg = model.add_dish_to_menu(target_section, dish_name, int(price_str), ingredients, new_stock)
    view.show_message(msg)

def handle_admin():
    while True:
        view.show_admin_menu()
        choice = view.ask_input("Ваш выбор")

        if choice == "1":
            orders = model.get_all_orders()
            view.show_orders_list(orders)
            if len(orders) > 0:
                action = view.ask_input("Удалить заказы ('все', номер столика или Enter)")
                if action != "":
                    if action.lower() == "все" or (action.isdigit() and 1 <= int(action) <= model.MAX_TABLES):
                        msg = model.delete_orders(action)
                        view.show_message(msg)
                    else:
                        view.show_error(f"Введите 'все' или номер столика от 1 до {model.MAX_TABLES}")

        elif choice == "2":
            stock = model.get_stock()
            view.show_stock(stock)

        elif choice == "3":
            stock = model.get_stock()
            ing_list = sorted(stock.keys())
            for i in range(len(ing_list)):
                print(f"{i + 1} - {ing_list[i]} (сейчас: {stock[ing_list[i]]} шт.)")
            print("N - Новый ингредиент")
            print("A - Прибавить ко всему +10 шт.")

            cmd = view.ask_input("Выберите действие").lower()
            if cmd == "a":
                view.show_message(model.restock_all())
            elif cmd == "n":
                new_ing = view.ask_input("Название нового ингредиента")
                qty = view.ask_input("Сколько штук добавить?")
                if new_ing != "" and not new_ing.isdigit() and qty.isdigit() and int(qty) > 0:
                    view.show_message(model.restock_single(new_ing, int(qty)))
                else:
                    view.show_error("Название должно быть текстом, а количество числом")
            elif cmd.isdigit() and 1 <= int(cmd) <= len(ing_list):
                qty = view.ask_input("Сколько штук добавить?")
                if qty.isdigit() and int(qty) > 0:
                    view.show_message(model.restock_single(ing_list[int(cmd) - 1], int(qty)))
                else:
                    view.show_error("Нужно ввести положительное число")
            else:
                view.show_error("Неизвестная команда")
        elif choice == "4":
            missing = model.get_out_of_stock_dishes()
            view.show_missing_dishes(missing)

        elif choice == "5":
            handle_add_dish()

        elif choice == "0":
            view.show_message("Выход из панели администратора")
            break
        else:
            view.show_error("Введите цифру от 0 до 5")

    def run_cafe():
        model.get_menu()
        model.get_stock()
        view.show_welcome()

        while True:
            view.show_auth_menu()
            choice = view.ask_input("Выберите 1, 2 или 0")

            if choice == "1":
                login = view.ask_input("Введите логин")
                password = view.ask_input("Введите пароль")
                ok, role_or_user, msg = model.login_user(login, password)
                if ok:
                    view.show_message(msg)
                    if role_or_user == "admin":
                        handle_admin()
                    else:
                        handle_customer(role_or_user)
                else:
                    view.show_error(msg)

            elif choice == "2":
                login = view.ask_input("Придумайте логин")
                password = view.ask_input("Придумайте пароль")
                ok, msg = model.register_user(login, password)
                if ok:
                    view.show_message(msg)
                    handle_customer(login)
                else:
                    view.show_error(msg)

            elif choice == "0":
                view.show_message("Работа программы завершена")
                break
            else:
                view.show_error("Введите 1, 2 или 0")
