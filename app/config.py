from pathlib import Path

# Коренева папка проєкту
BASE_DIR = Path(__file__).resolve().parent.parent

# Папка з метеорологічними даними
DATA_DIR = BASE_DIR / "data"

# Файл для тестування
TEST_FILE = DATA_DIR / "weather_test.csv"

# Оригінальний файл Davis
ORIGINAL_FILE = DATA_DIR / "weather.csv"

# Файл, з яким зараз працює програма
DATA_FILE = TEST_FILE