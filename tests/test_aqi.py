
import pytest

from analytics.pollution_analysis import (
    calculate_pm25_sub_index,
    calculate_pm10_sub_index,
    get_aqi_category,
    analyze_pollution,
)


def test_pm25_sub_index():
    result = calculate_pm25_sub_index(30)

    assert result == 50.0


def test_pm10_sub_index():
    result = calculate_pm10_sub_index(50)

    assert result == 50.0


@pytest.mark.parametrize(
    "index, expected",
    [
        (0, "Good"),
        (50, "Good"),
        (75, "Satisfactory"),
        (150, "Moderate"),
        (250, "Poor"),
        (350, "Very Poor"),
        (450, "Severe"),
    ],
)
def test_pollution_categories(index, expected):
    assert get_aqi_category(index) == expected


def test_pollution_analysis():
    result = analyze_pollution(
        pm25=32,
        pm10=70,
    )

    assert result["pm25"] == 32
    assert result["pm10"] == 70
    assert result["particulate_index"] is not None
    assert result["is_complete_official_aqi"] is False


def test_negative_pm25_rejected():
    with pytest.raises(ValueError):
        calculate_pm25_sub_index(-5)


def test_negative_pm10_rejected():
    with pytest.raises(ValueError):
        calculate_pm10_sub_index(-5)


def test_out_of_range_category():
    assert get_aqi_category(600) == "Out of range"


def test_unavailable_category():
    assert get_aqi_category(None) == "Unavailable"
