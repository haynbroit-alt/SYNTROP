from __future__ import annotations

import pytest

from syntrop.glotec import compare_prediction, compute_glotec_stats

SAMPLE_GEOJSON = {
    "type": "FeatureCollection",
    "features": [
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [-10.0, 45.0]}, "properties": {"tec": 10.0}},
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [2.3, 48.8]}, "properties": {"tec": 14.0}},
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [15.0, 50.0]}, "properties": {"tec": 18.0}},
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [140.0, -30.0]}, "properties": {"tec": 30.0}},
        {"type": "Feature", "geometry": {"type": "Point", "coordinates": [0.0, 0.0]}, "properties": {"tec": None}},
    ],
}


def test_compute_glotec_stats_global() -> None:
    stats = compute_glotec_stats(
        SAMPLE_GEOJSON,
        time_tag="2026-12-20T16:35:00Z",
        source_url="https://example.invalid/glotec.geojson",
    )
    assert stats.total_features == 5
    assert stats.valid_points == 4
    assert stats.min_tecu == 10.0
    assert stats.max_tecu == 30.0
    assert stats.mean_tecu == 18.0
    assert stats.median_tecu == 16.0
    assert stats.p95_tecu == pytest.approx(28.2, abs=0.01)


def test_compute_glotec_stats_regional_filter() -> None:
    stats = compute_glotec_stats(
        SAMPLE_GEOJSON,
        time_tag="2026-12-20T16:35:00Z",
        source_url="https://example.invalid/glotec.geojson",
        lat_bounds=(40.0, 55.0),
        lon_bounds=(-15.0, 20.0),
    )
    assert stats.valid_points == 3
    assert stats.mean_tecu == 14.0


def test_compare_prediction() -> None:
    c = compare_prediction(observed_tecu=13.5, predicted_tecu=12.477, sigma_tecu=2.54)
    assert c.error_tecu == pytest.approx(1.023)
    assert c.within_1sigma is True
    assert c.within_2sigma is True

    with pytest.raises(ValueError):
        compare_prediction(10.0, 10.0, 0.0)
