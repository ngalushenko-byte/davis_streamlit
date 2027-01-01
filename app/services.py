from collections import Counter
import math


def convert_to_float(value):
    """Перетворює значення на число або повертає None."""
    try:
        if value is None or (isinstance(value, str) and not value.strip()):
            return None
        return float(value)
    except (ValueError, TypeError):
        return None


def calculate_statistics(values):
    """Обчислює середнє, мінімальне та максимальне значення."""
    valid = [convert_to_float(value) for value in values]
    valid = [value for value in valid if value is not None]
    if not valid:
        return None
    return {
        "average": sum(valid) / len(valid),
        "minimum": min(valid),
        "maximum": max(valid),
        "valid_count": len(valid),
    }


def validate_data(data):
    """Знаходить пропуски та некоректні значення у вибраних колонках."""
    problems = []
    checks = [
        ("Barometer - mb", "Атмосферний тиск", "numeric"),
        ("Temp 1 - °C", "Температура ґрунту", "numeric"),
        ("Avg Wind Speed - m/s", "Середня швидкість вітру", "nonnegative"),
    ]

    for column, label, rule in checks:
        missing, invalid = [], []
        for row in data:
            value = row.get(column)
            timestamp = row.get("Date & Time", "час не вказано")
            if value is None or (isinstance(value, str) and not value.strip()):
                missing.append(timestamp)
                continue
            number = convert_to_float(value)
            if number is None:
                invalid.append((timestamp, value, "значення не є числом"))
            elif rule == "nonnegative" and number < 0:
                invalid.append((timestamp, value, "від'ємне значення"))

        if missing:
            problems.append({
                "label": label, "kind": "missing",
                "count": len(missing), "records": missing,
            })
        if invalid:
            problems.append({
                "label": label, "kind": "invalid",
                "count": len(invalid), "records": invalid,
            })
    return problems


def analyze_temperature(data):
    """Аналізує температуру повітря за добу."""
    average = calculate_statistics([row["Temp - °C"] for row in data])
    maximum = calculate_statistics([row["High Temp - °C"] for row in data])
    minimum = calculate_statistics([row["Low Temp - °C"] for row in data])
    return {
        "average": average["average"] if average else None,
        "maximum": maximum["maximum"] if maximum else None,
        "minimum": minimum["minimum"] if minimum else None,
    }


def analyze_soil_temperature(data):
    """Аналізує температуру ґрунту за добу."""
    average = calculate_statistics([row["Temp 1 - °C"] for row in data])
    maximum = calculate_statistics([row["High Temp 1 - °C"] for row in data])
    minimum = calculate_statistics([row["Low Temp 1 - °C"] for row in data])
    return {
        "average": average["average"] if average else None,
        "maximum": maximum["maximum"] if maximum else None,
        "minimum": minimum["minimum"] if minimum else None,
    }


def analyze_pressure(data):
    """Аналізує атмосферний тиск за добу."""
    average = calculate_statistics([row["Barometer - mb"] for row in data])
    maximum = calculate_statistics([row["High Bar - mb"] for row in data])
    minimum = calculate_statistics([row["Low Bar - mb"] for row in data])
    return {
        "average": average["average"] if average else None,
        "maximum": maximum["maximum"] if maximum else None,
        "minimum": minimum["minimum"] if minimum else None,
    }


def analyze_wind(data):
    """Аналізує швидкість вітру; від'ємні значення не враховує."""
    average_values, high_values = [], []

    for row in data:
        average = convert_to_float(row.get("Avg Wind Speed - m/s"))
        maximum = convert_to_float(row.get("High Wind Speed - m/s"))

        if average is not None and average >= 0:
            average_values.append(average)

        if maximum is not None and maximum >= 0:
            high_values.append(maximum)

    average = calculate_statistics(average_values)
    maximum = calculate_statistics(high_values)

    return {
        "average": average["average"] if average else None,
        "minimum": min(average_values) if average_values else None,
        "maximum": maximum["maximum"] if maximum else None,
    }


def analyze_rainfall(data):
    """Обчислює загальну кількість опадів за добу."""

    try:
        values = [convert_to_float(row["Rain - mm"]) for row in data]

    except KeyError:
        print("Дані про опади у файлі відсутні.")
        return None

    values = [value for value in values if value is not None]
    return sum(values) if values else None


def analyze_wind_direction(data):
    """Аналізує частоту напрямків вітру за добу."""
    directions = [
        row["Prevailing Wind Dir"].strip()
        for row in data
        if row.get("Prevailing Wind Dir")
        and row["Prevailing Wind Dir"].strip()
    ]
    if not directions:
        return None
    counts = Counter(directions)
    return {
        "counts": dict(counts),
        "prevailing": counts.most_common(1)[0][0],
    }


def analyze_humidity(data):
    """Аналізує відносну вологість повітря за добу."""
    average = calculate_statistics([row["Hum - %"] for row in data])
    maximum = calculate_statistics([row["High Hum - %"] for row in data])
    minimum = calculate_statistics([row["Low Hum - %"] for row in data])
    return {
        "average": average["average"] if average else None,
        "maximum": maximum["maximum"] if maximum else None,
        "minimum": minimum["minimum"] if minimum else None,
    }


def analyze_vpd(data):
    """Обчислює дефіцит тиску водяної пари за добу."""
    values = []
    for row in data:
        temperature = convert_to_float(row["Temp - °C"])
        humidity = convert_to_float(row["Hum - %"])
        if temperature is None or humidity is None or not 0 <= humidity <= 100:
            continue
        saturation_pressure = 0.6108 * math.exp(
            (17.27 * temperature) / (temperature + 237.3)
        )
        values.append(saturation_pressure * (1 - humidity / 100))
    return calculate_statistics(values)
