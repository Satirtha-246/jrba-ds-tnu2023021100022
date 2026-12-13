import pandas as pd
import pytest

import abtest
import analysis
import forecast
import stats_utils


@pytest.fixture(scope="module")
def orders():
    return analysis.clean_orders(analysis.load_raw("data/orders.csv"))


def test_clean_orders_row_count(orders):
    assert len(orders) == 1196


def test_pct_change_uses_old_value():
    assert stats_utils.pct_change(200, 250) == 25.0


def test_sample_size_per_group():
    assert abtest.sample_size_per_group(0.04, 0.008) == 10317


def test_forecast_split():
    train, test = forecast.time_split(forecast.load_weekly())
    assert (len(train), len(test)) == (88, 16)


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_pct_change_decrease_uses_old_value():
    assert stats_utils.pct_change(250, 200) == -20.0


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_sample_std_uses_n_minus_one():
    assert stats_utils.sample_std([2, 4, 4, 4, 5, 5, 7, 9]) == 2.138


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_sample_std_requires_two_values():
    with pytest.raises(ValueError):
        stats_utils.sample_std([5])


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_proportion_interval():
    assert stats_utils.proportion_ci(48, 1200) == (0.0289, 0.0511)


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_two_sided_p_positive_z():
    assert stats_utils.two_sided_p(1.96) == 0.05


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_two_sided_p_negative_z():
    assert stats_utils.two_sided_p(-2.896) == 0.0038


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_two_sided_p_zero_z():
    assert stats_utils.two_sided_p(0) == 1.0


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_bonferroni_scales_each_p_value():
    assert stats_utils.bonferroni([0.0001, 0.1343, 0.0384]) == [
        0.0003,
        0.4029,
        0.1152,
    ]


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_bonferroni_caps_at_one():
    assert stats_utils.bonferroni([0.02, 0.5]) == [0.04, 1.0]


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_mape_skips_zero_actuals():
    assert stats_utils.mape([100, 0, 200], [90, 5, 230]) == 12.5


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_mape_all_zero_actuals_is_undefined():
    assert pd.isna(stats_utils.mape([0, 0], [1, 2]))


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_clean_orders_does_not_mutate_raw_input():
    raw = analysis.load_raw("data/orders.csv")
    original = raw.copy(deep=True)
    analysis.clean_orders(raw)
    pd.testing.assert_frame_equal(raw, original)


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_order_kpis_match_check_table(orders):
    values = analysis.kpis(orders)
    assert values["customers"] == 329
    assert values["revenue"] == 2926610
    assert values["late_pct"] == 13.0


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_late_rate_table_contains_all_zones_and_couriers(orders):
    table = analysis.late_rate_table(orders)
    assert list(table.columns) == ["Tamil Nadu", "Other South", "Rest of India", "All"]
    assert table.loc["SwiftShip", "All"] == 15.9


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_proportion_test_is_two_sided_and_symmetric():
    forward = abtest.proportion_test(200, 5000, 250, 5000)
    reverse = abtest.proportion_test(250, 5000, 200, 5000)
    assert forward["p_value"] == reverse["p_value"] == 0.0159
    assert forward["diff"] == 0.01
    assert reverse["diff"] == -0.01


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_srm_check():
    assert abtest.srm_check(5000, 5300) == 0.0031


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_segment_report_adjusts_for_three_devices():
    table = abtest.segment_report(abtest.load_experiment(), by="device")
    assert list(table.index) == ["Android", "Desktop", "iOS"]
    assert table.loc["iOS", "p_bonferroni"] == 0.1152


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_baseline_forecast_uses_last_eight_training_weeks():
    train, test = forecast.time_split(forecast.load_weekly())
    baseline = forecast.baseline_forecast(train, test)
    expected = train["orders"].tail(8).mean()
    assert baseline.index.equals(test.index)
    assert (baseline == expected).all()


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_forecast_error_metrics():
    assert forecast.mae([10, 20], [12, 17]) == 2.5
    assert forecast.mape([100, 200], [110, 180]) == 10.0


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_forecast_what_if_interval():
    model = forecast.fit_model(forecast.load_weekly())
    assert forecast.what_if(model, 107, 1, 25, 15) == (721, 680, 761)


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_load_weekly_sorts_and_numbers_rows(tmp_path):
    csv_path = tmp_path / "weeks.csv"
    csv_path.write_text(
        "week_start,orders,ad_spend_k,discount_pct,festival\n"
        "2024-01-08,20,1,0,0\n"
        "2024-01-01,10,1,0,0\n",
        encoding="utf-8",
    )
    data = forecast.load_weekly(csv_path)
    assert list(data["week_no"]) == [1, 2]
    assert list(data["orders"]) == [10, 20]


# AI-assisted (Codex); run the assignment checks and review before submission.
def test_abtest_main_prints_summary(capsys):
    assert abtest.main(["data/experiment.csv"]) == 0
    output = capsys.readouterr().out
    assert "Users: A 12018, B 11982" in output
