from app.services import convert_to_float, calculate_statistics, analyze_wind


def test_convert_to_float():
    assert convert_to_float("12.5") == 12.5
    assert convert_to_float("abc") is None


def test_calculate_statistics():
    result = calculate_statistics([2, 4, 6])

    assert result["average"] == 4
    assert result["minimum"] == 2
    assert result["maximum"] == 6


def test_analyze_wind():
    data = [
        {
            "Avg Wind Speed - m/s": "2.0",
            "High Wind Speed - m/s": "5.0",
        },
        {
            "Avg Wind Speed - m/s": "4.0",
            "High Wind Speed - m/s": "7.0",
        },
    ]

    result = analyze_wind(data)

    assert result["average"] == 3
    assert result["minimum"] == 2
    assert result["maximum"] == 7
    