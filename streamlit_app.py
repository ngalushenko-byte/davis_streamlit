
import math
from datetime import datetime

import pandas as pd
import streamlit as st

from app.data_loader import load_weather_data
from app.exceptions import DataLoadError
from app.services import (
    analyze_temperature,
    analyze_soil_temperature,
    analyze_pressure,
    analyze_wind,
    analyze_rainfall,
    analyze_humidity,
    analyze_vpd,
    analyze_wind_direction,
)


st.set_page_config(
    page_title="Аналіз метеоданих Davis",
    page_icon="🌦️",
    layout="wide",
)

st.title("Аналіз метеорологічних даних Davis")
st.caption(
    "Завантажте CSV-файл метеостанції Davis, "
    "оберіть дату та показник для перегляду результатів."
)

uploaded_file = st.file_uploader(
    "Завантажити метеорологічний файл CSV",
    type=["csv"],
)

if uploaded_file is None:
    st.info("Завантажте CSV-файл, щоб розпочати аналіз.")
    st.stop()

try:
    data = load_weather_data(uploaded_file)
except (DataLoadError, UnicodeDecodeError, OSError) as error:
    st.error(f"Не вдалося завантажити файл: {error}")
    st.stop()

if not data:
    st.warning("У файлі немає метеорологічних спостережень.")
    st.stop()


def parse_date(value):
    """Перетворює дату Davis на об'єкт дати."""
    if not value:
        return None

    formats = [
        "%m/%d/%y %H:%M",
        "%m/%d/%Y %H:%M",
        "%m/%d/%y %H:%M:%S",
        "%m/%d/%Y %H:%M:%S",
    ]

    for date_format in formats:
        try:
            return datetime.strptime(value.strip(), date_format)
        except ValueError:
            continue

    return None


dated_rows = []

for row in data:
    observation_date = parse_date(row.get("Date & Time"))
    if observation_date is not None:
        dated_rows.append((observation_date, row))

if not dated_rows:
    st.error("Не вдалося розпізнати дати у колонці Date & Time.")
    st.stop()


# Фільтри
st.sidebar.header("Параметри аналізу")

available_dates = sorted({
    observation_date.date()
    for observation_date, row in dated_rows
})

selected_date = st.sidebar.selectbox(
    "Дата спостережень",
    available_dates,
    format_func=lambda value: value.strftime("%d.%m.%Y"),
)

indicators = {
    "Температура повітря": "Temp - °C",
    "Температура ґрунту": "Temp 1 - °C",
    "Атмосферний тиск": "Barometer - mb",
    "Швидкість вітру": "Avg Wind Speed - m/s",
    "Відносна вологість": "Hum - %",
    "Опади": "Rain - mm",
    "Дефіцит тиску водяної пари (VPD)": None,
    "Напрямок вітру": "Prevailing Wind Dir",
}

selected_indicator = st.sidebar.selectbox(
    "Метеорологічний показник",
    list(indicators.keys()),
)

selected_column = indicators[selected_indicator]

day_rows = [
    row
    for observation_date, row in dated_rows
    if observation_date.date() == selected_date
]

if not day_rows:
    st.warning("Для вибраної дати немає спостережень.")
    st.stop()

if selected_column is not None and selected_column not in day_rows[0]:
    st.warning(
        f"У файлі відсутня колонка для показника "
        f"«{selected_indicator}»."
    )
    st.stop()


# Розрахунок показників
try:
    statistics = None
    direction_result = None

    analyses = {
        "Температура повітря": analyze_temperature,
        "Температура ґрунту": analyze_soil_temperature,
        "Атмосферний тиск": analyze_pressure,
        "Швидкість вітру": analyze_wind,
        "Відносна вологість": analyze_humidity,
    }

    if selected_indicator == "Опади":
        result = analyze_rainfall(day_rows)
        statistics = {
            "average": None,
            "minimum": None,
            "maximum": result,
        }

    elif selected_indicator == "Дефіцит тиску водяної пари (VPD)":
        statistics = analyze_vpd(day_rows)

    elif selected_indicator == "Напрямок вітру":
        direction_result = analyze_wind_direction(day_rows)

    else:
        statistics = analyses[selected_indicator](day_rows)

    # Переведення атмосферного тиску в мм рт. ст.
    if selected_indicator == "Атмосферний тиск" and statistics:
        for key in ("average", "minimum", "maximum"):
            if statistics[key] is not None:
                statistics[key] *= 0.750062

except (KeyError, TypeError, ValueError) as error:
    st.error(f"Помилка під час аналізу даних: {error}")
    st.stop()

# Картки результатів
st.subheader(f"{selected_indicator} — {selected_date.strftime('%d.%m.%Y')}")

if selected_indicator == "Напрямок вітру":

    if direction_result is None:
        st.warning("Немає даних про напрямок вітру.")
    else:
        st.metric("Переважний напрямок", direction_result["prevailing"])

        st.write("Частота напрямків вітру:")
        direction_df = pd.DataFrame(
            list(direction_result["counts"].items()),
            columns=["Напрямок", "Кількість спостережень"],
        )
        st.dataframe(direction_df, use_container_width=True, hide_index=True)

elif selected_indicator == "Опади":

    if statistics["maximum"] is None:
        st.warning("Недостатньо коректних даних для розрахунку опадів.")
    else:
        st.metric("Сума опадів", f"{statistics['maximum']:.2f} мм")

else:
    if statistics is None or statistics.get("average") is None:
        st.warning("Недостатньо коректних даних для розрахунку.")
    else:
        unit = ""

        if selected_indicator == "Температура повітря" or selected_indicator == "Температура ґрунту":
            unit = " °C"
        elif selected_indicator == "Атмосферний тиск":
            unit = " мм рт. ст."
        elif selected_indicator == "Швидкість вітру":
            unit = " м/с"
        elif selected_indicator == "Відносна вологість":
            unit = " %"
        elif "VPD" in selected_indicator:
            unit = " кПа"

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Середнє значення",
            f"{statistics['average']:.2f}{unit}",
        )

        col2.metric(
            "Максимум",
            f"{statistics['maximum']:.2f}{unit}"
            if statistics.get("maximum") is not None else "Н/Д",
        )

        col3.metric(
            "Мінімум",
            f"{statistics['minimum']:.2f}{unit}"
            if statistics.get("minimum") is not None else "Н/Д",
        )


# Таблиця спостережень
st.subheader("Таблиця спостережень")

table_data = []

for observation_date, row in dated_rows:
    if observation_date.date() != selected_date:
        continue

    record = {"Час": observation_date.strftime("%H:%M")}

    if selected_indicator == "Дефіцит тиску водяної пари (VPD)":
        temperature = pd.to_numeric(row.get("Temp - °C"), errors="coerce")
        humidity = pd.to_numeric(row.get("Hum - %"), errors="coerce")

        if pd.notna(temperature) and pd.notna(humidity) and 0 <= humidity <= 100:
            saturation = 0.6108 * math.exp(
                (17.27 * temperature) / (temperature + 237.3)
            )
            record["VPD, кПа"] = saturation * (1 - humidity / 100)
        else:
            record["VPD, кПа"] = None

    elif selected_indicator == "Атмосферний тиск":
        pressure = pd.to_numeric(row.get(selected_column), errors="coerce")
        record[selected_indicator] = (
            pressure * 0.750062 if pd.notna(pressure) else None
        )

    else:
        record[selected_indicator] = row.get(selected_column)

    table_data.append(record)

table_df = pd.DataFrame(table_data)
st.dataframe(table_df, use_container_width=True, hide_index=True)


# Графік
st.subheader("Зміна показника протягом доби")

if selected_indicator == "Напрямок вітру":

    if direction_result is not None:
        direction_chart = pd.DataFrame(
            list(direction_result["counts"].items()),
            columns=["Напрямок", "Кількість спостережень"],
        )
        st.bar_chart(
            direction_chart.set_index("Напрямок")
        )
    else:
        st.warning("Немає даних для побудови графіка.")

else:
    if selected_indicator == "Дефіцит тиску водяної пари (VPD)":
        value_column = "VPD, кПа"
    else:
        value_column = selected_indicator

    chart_df = table_df[["Час", value_column]].copy()
    chart_df[value_column] = pd.to_numeric(
        chart_df[value_column],
        errors="coerce",
    )

    if selected_indicator == "Швидкість вітру":
        chart_df.loc[chart_df[value_column] < 0, value_column] = None

    chart_df = chart_df.dropna()

    if chart_df.empty:
        st.warning("Немає коректних значень для побудови графіка.")
    else:
        st.line_chart(
            chart_df.set_index("Час"),
            y=value_column,
        )
