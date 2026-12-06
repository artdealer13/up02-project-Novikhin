catalog = [
    {"name": "Кроссовки", "price": 8500, "qty": 3},
    {"name": "Ботинки", "price": 15000, "qty": 1},
    {"name": "Туфли", "price": 12000, "qty": 5},
    {"name": "Сандалии", "price": 4500, "qty": 8},
    {"name": "Кеды", "price": 6000, "qty": 2},
]

# Добавляем статус и сортируем: сначала «много», потом «мало»
for item in catalog:
    item["status"] = "много" if item["qty"] > 5 else "мало"

# Сортировка: «много» первыми (False < True при reverse=True)
sorted_catalog = sorted(catalog, key=lambda x: x["qty"] <= 5)

print("Каталог с индикатором:")
for i, item in enumerate(sorted_catalog, 1):
    print(f"{i}. {item['name']:<10} — {item['qty']} шт. → {item['status']}")
