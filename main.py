from datetime import datetime
from app.exceptions import DataLoadError
from app.data_loader import load_weather_data
from app.services import (
    analyze_temperature,
    analyze_soil_temperature,
    analyze_pressure,
    analyze_wind,
    analyze_rainfall,
    analyze_wind_direction,
    analyze_humidity,
    analyze_vpd,
    validate_data,
)


def print_stat(label, value, unit=""):
    """Виводить значення або повідомляє, що його неможливо обчислити."""
    if value is None:
        print(f"{label}: недостатньо коректних даних")
    else:
        print(f"{label}: {value:.2f}{unit}")


try:
    data = load_weather_data()
except DataLoadError as error:
    print(f"Помилка завантаження даних: {error}")
    exit()
observation_date = datetime.strptime(
    data[0]["Date & Time"],
    "%m/%d/%y %H:%M"
).strftime("%d.%m.%Y")

print("Дата спостережень:", observation_date)
print("Кількість завантажених рядків:", len(data))

temperature = analyze_temperature(data)
soil_temperature = analyze_soil_temperature(data)
pressure = analyze_pressure(data)
wind = analyze_wind(data)
rainfall = analyze_rainfall(data)
wind_direction = analyze_wind_direction(data)
humidity = analyze_humidity(data)
vpd = analyze_vpd(data)
data_problems = validate_data(data)


print("\nАналіз температури повітря за добу:")
print_stat("Середня температура", temperature["average"], " °C")
print_stat("Максимальна температура", temperature["maximum"], " °C")
print_stat("Мінімальна температура", temperature["minimum"], " °C")


print("\nАналіз температури ґрунту за добу:")
print_stat("Середня температура", soil_temperature["average"], " °C")
print_stat("Максимальна температура", soil_temperature["maximum"], " °C")
print_stat("Мінімальна температура", soil_temperature["minimum"], " °C")


print("\nАналіз атмосферного тиску за добу:")
for label, key in (
    ("Середній тиск", "average"),
    ("Максимальний тиск", "maximum"),
    ("Мінімальний тиск", "minimum"),
):
    value = pressure[key]

    if value is None:
        print_stat(label, None)
    else:
        print(
            f"{label}: {value:.2f} мбар "
            f"({value * 0.750062:.2f} мм рт. ст.)"
        )


print("\nАналіз опадів за добу:")
if rainfall is None:
    print("Опади не розраховано.")
else:
    print(f"Загальна кількість опадів: {rainfall:.2f} мм")


print("\nАналіз швидкості вітру за добу:")
for label, key in (
    ("Середня швидкість", "average"),
    ("Максимальна швидкість", "maximum"),
):
    value = wind[key]

    if value is None:
        print_stat(label, None)
    else:
        print(
            f"{label}: {value:.2f} м/с "
            f"({value * 3.6:.2f} км/год)"
        )


print("\nАналіз напрямку вітру за добу:")
if wind_direction is None:
    print("Немає коректних даних про напрямок вітру.")
else:
    print(f"Переважаючий напрямок: {wind_direction['prevailing']}")
    print("Частота напрямків:")

    for direction, count in wind_direction["counts"].items():
        print(f"{direction}: {count} інтервалів")


print("\nАналіз відносної вологості за добу:")
print_stat("Середня вологість", humidity["average"], " %")
print_stat("Максимальна вологість", humidity["maximum"], " %")
print_stat("Мінімальна вологість", humidity["minimum"], " %")


print("\nАналіз дефіциту тиску водяної пари (VPD) за добу:")
if vpd is None:
    print("Недостатньо коректних даних для розрахунку VPD.")
else:
    print_stat("Середній VPD", vpd["average"], " кПа")
    print_stat("Максимальний VPD", vpd["maximum"], " кПа")
    print_stat("Мінімальний VPD", vpd["minimum"], " кПа")


print("\nПЕРЕВІРКА ЯКОСТІ ДАНИХ")
if not data_problems:
    print("Проблем із перевіреними значеннями не виявлено.")
else:
    print("Увага! Виявлено проблеми:")

    for problem in data_problems:
        if problem["kind"] == "missing":
            print(
                f"\n{problem['label']}: "
                f"відсутнє значення ({problem['count']})."
            )

            for timestamp in problem["records"]:
                print(f"  - {timestamp}")
        else:
            print(
                f"\n{problem['label']}: "
                f"некоректне значення ({problem['count']})."
            )

            for timestamp, value, reason in problem["records"]:
                print(f"  - {timestamp}: {value!r} — {reason}.")