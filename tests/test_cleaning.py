"""Unit tests for data cleaning, city mapping, and midnight-boundary IST normalization."""

import pandas as pd

from src.cleaning import CITY_MAPPING, clean_orders, normalize_timestamps_to_ist


def test_city_mapping_covers_all_variants():
    assert len(CITY_MAPPING) == 13
    assert set(CITY_MAPPING.values()) == {"Bengaluru", "Mumbai", "Gurugram", "Hyderabad"}


def test_midnight_boundary_utc_to_ist():
    df = pd.DataFrame(
        {
            "source_system": ["legacy_pos", "legacy_pos", "legacy_pos", "app"],
            "created_at": [
                "2026-10-01T18:30:00Z",  # 00:00:00 IST -> Night
                "2026-10-01T22:29:59Z",  # 03:59:59 IST -> Night
                "2026-10-01T22:30:00Z",  # 04:00:00 IST -> Day
                "2026-10-02 01:15:00",   # 01:15:00 IST -> Night
            ],
        }
    )
    res = normalize_timestamps_to_ist(df)
    assert list(res["order_hour_ist"]) == [0, 3, 4, 1]
    assert list(res["is_night"]) == [True, True, False, True]


def test_clean_orders_dedup_test_and_refunds():
    raw = pd.DataFrame(
        {
            "order_id": ["O1", "O1", "O1", "O2", "O3"],
            "customer_id": ["C1", "C1", "C1", "C2", "C3"],
            "store_id": ["S1", "S1", "S1", "S1", "S1"],
            "rider_id": ["R1", "R1", "R1", "R1", "R1"],
            "city": ["BLR", "BLR", "BLR", "Bombay", "Gurgaon"],
            "created_at": [
                "2026-10-01 01:00:00",
                "2026-10-01 01:00:00",
                "2026-10-01 02:00:00",
                "2026-10-01 10:00:00",
                "2026-10-01 11:00:00",
            ],
            "source_system": ["app", "app", "app", "app", "app"],
            "status": ["DELIVERED", "DELIVERED", "REFUNDED", "DELIVERED", "CANCELLED"],
            "gmv": [500.0, 500.0, -500.0, 300.0, 200.0],
            "discount": [0.0, 0.0, 0.0, 0.0, 0.0],
            "delivery_fee": [20.0, 20.0, 0.0, 20.0, 0.0],
            "promo_code": [None, None, None, None, None],
            "promised_minutes": [20, 20, 20, 20, 20],
            "delivered_minutes": [18.0, 18.0, 18.0, 19.0, None],
            "is_test": [False, False, False, True, False],
        }
    )
    out = clean_orders(raw)
    assert len(out["cleaned_orders"]) == 1
    assert len(out["cleaned_refunds"]) == 1
    assert len(out["cancelled_orders"]) == 1
    assert out["cleaned_orders"].iloc[0]["city"] == "Bengaluru"
