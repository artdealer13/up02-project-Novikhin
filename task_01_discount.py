price = float(input('Введите цену: '))
discount = float(input('Введите скидку (%): '))
result = price * (100 - discount) / 100
print(f'Цена со скидкой: {result:.2f} руб.')