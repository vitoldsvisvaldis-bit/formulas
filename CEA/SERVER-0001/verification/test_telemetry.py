from app.telemetry import FIELD_NAMES, FIELD_COUNT, parse_csv_line


def test_field_contract():
    assert FIELD_COUNT == 24
    assert len(FIELD_NAMES) == 24


def test_full_frame():
    line = ",".join(str(index + 1) for index in range(24))

    data = parse_csv_line(line)

    assert len(data) == 24
    assert data["t1"] == 1.0
    assert data["active_mode"] == 24.0


def test_null_sentinel():
    values = ["0"] * 24
    values[9] = "-999"
    values[10] = "nan"

    data = parse_csv_line(",".join(values))

    assert data["ph_raw_adc"] is None
    assert data["ph_voltage"] is None


def test_invalid_value():
    values = ["0"] * 24
    values[4] = "INVALID"

    data = parse_csv_line(",".join(values))

    assert data["t2"] is None


def test_missing_fields():
    data = parse_csv_line("1,2,3")

    assert data["t1"] == 1.0
    assert data["h1"] == 2.0
    assert data["vpd1"] == 3.0

    for field_name in FIELD_NAMES[3:]:
        assert data[field_name] is None


def test_extra_fields_are_ignored():
    values = ["0"] * 26

    data = parse_csv_line(",".join(values))

    assert len(data) == 24
    assert list(data) == list(FIELD_NAMES)
