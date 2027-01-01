import csv

from app.config import DATA_FILE
from app.exceptions import DataLoadError


def load_weather_data(source=DATA_FILE):
    """Зчитує метеорологічні дані з CSV-файлу Davis."""

    try:
        # Якщо передано завантажений через Streamlit файл.
        if hasattr(source, "getvalue"):
            content = source.getvalue().decode("cp1252")
            lines = content.splitlines(keepends=True)

        # Якщо передано шлях до файлу.
        else:
            with open(source, "r", encoding="cp1252", newline="") as file:
                lines = file.readlines()

        header_index = None

        # Знаходимо рядок із заголовками таблиці.
        for index, line in enumerate(lines):
            if "Date & Time" in line:
                header_index = index
                break

        if header_index is None:
            raise DataLoadError("Не знайдено заголовок таблиці Date & Time.")

        reader = csv.DictReader(lines[header_index:])

        return list(reader)

    except FileNotFoundError:
        raise DataLoadError(f"Файл не знайдено: {source}")