from datetime import timedelta

from src.config import DATA_DIR, FUSO


def test_data_dir():
    assert DATA_DIR.name == "data"


def test_fuso_utc_menos_3():
    assert FUSO.utcoffset(None) == timedelta(hours=-3)