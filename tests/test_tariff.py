from datetime import datetime
from zoneinfo import ZoneInfo

from deye_monitor import analytics as A

TZ = "Europe/Kyiv"


def test_zones():
    t = A.Tariff(day=4.32, night=2.16)
    assert t.at(22) == 4.32 and t.at(23) == 2.16 and t.at(0) == 2.16 and t.at(6) == 2.16 and t.at(7) == 4.32
    assert abs(t.blended - (16 * 4.32 + 8 * 2.16) / 24) < 1e-9
    assert A.Tariff(day=4.32).at(3) == 4.32
    assert A.as_tariff(4.32).night is None


def _flat(day: str, watts: float):
    s = datetime.fromisoformat(day).replace(tzinfo=ZoneInfo(TZ)).timestamp()
    return [{"ts": s + i * 300, "grid_power": watts, "load_power": watts} for i in range(289)]


def test_import_cost_two_zone():
    pts = _flat("2026-12-01", 1000)  # 1 kW for 24 h: 16 kWh by day, 8 kWh at night
    assert abs(A.import_cost_uah(pts, 4.32, TZ) - 24 * 4.32) < 0.01
    assert abs(A.import_cost_uah(pts, A.Tariff(4.32, 2.16), TZ) - (16 * 4.32 + 8 * 2.16)) < 0.01
    assert abs(A.energy_stats(pts, A.Tariff(4.32, 2.16), TZ).cost_uah - (16 * 4.32 + 8 * 2.16)) < 0.01
