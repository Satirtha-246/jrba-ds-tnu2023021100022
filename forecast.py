"""Forecast weekly orders and estimate associations with promotions and ads."""

import argparse
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import statsmodels.formula.api as smf


FORMULA = "orders ~ week_no + festival + ad_spend_k + discount_pct"
NO_FESTIVAL = "orders ~ week_no + ad_spend_k + discount_pct"


# AI-assisted (Codex), reviewed against the assignment specification and data.
def load_weekly(path="data/weekly_orders.csv"):
    """Read weekly order history and add its sequential time index."""
    df = pd.read_csv(path, parse_dates=["week_start"])
    df = df.sort_values("week_start").reset_index(drop=True)
    df["week_no"] = range(1, len(df) + 1)
    return df


# AI-assisted (Codex), reviewed against the assignment specification and data.
def time_split(df, test_weeks=16):
    """Return chronological training and test slices without shuffling."""
    if test_weeks <= 0 or test_weeks >= len(df):
        raise ValueError("test_weeks must be between zero and the data length")
    split_at = len(df) - test_weeks
    return df.iloc[:split_at].copy(), df.iloc[split_at:].copy()


# AI-assisted (Codex), reviewed against the assignment specification and data.
def fit_model(train, formula=FORMULA):
    """Fit an ordinary least-squares model from a statsmodels formula."""
    return smf.ols(formula, data=train).fit()


# AI-assisted (Codex), reviewed against the assignment specification and data.
def coef_table(results):
    """Return coefficient estimates, 95% intervals, and p-values in model order."""
    confidence = results.conf_int(alpha=0.05)
    table = pd.DataFrame(
        {
            "coef": results.params,
            "ci_low": confidence.iloc[:, 0],
            "ci_high": confidence.iloc[:, 1],
            "p_value": results.pvalues,
        }
    )
    table.index.name = "term"
    return table.round(3)


# AI-assisted (Codex), reviewed against the assignment specification and data.
def baseline_forecast(train, test):
    """Predict each test week with the mean orders from the last 8 train weeks."""
    recent_mean = train["orders"].tail(8).mean()
    return pd.Series(recent_mean, index=test.index, name="baseline")


# AI-assisted (Codex), reviewed against the assignment specification and data.
def mae(actual, predicted):
    """Return mean absolute error rounded to one decimal place."""
    actual_values = pd.Series(actual, dtype=float).reset_index(drop=True)
    predicted_values = pd.Series(predicted, dtype=float).reset_index(drop=True)
    return round(float((actual_values - predicted_values).abs().mean()), 1)


# AI-assisted (Codex), reviewed against the assignment specification and data.
def mape(actual, predicted):
    """Return mean absolute percentage error in percent, rounded to one decimal."""
    actual_values = pd.Series(actual, dtype=float).reset_index(drop=True)
    predicted_values = pd.Series(predicted, dtype=float).reset_index(drop=True)
    nonzero = actual_values.ne(0)
    if not nonzero.any():
        return float("nan")
    errors = (actual_values[nonzero] - predicted_values[nonzero]).abs()
    return round(float((errors / actual_values[nonzero]).mean() * 100), 1)


# AI-assisted (Codex), reviewed against the assignment specification and data.
def what_if(results, week_no, festival, ad_spend_k, discount_pct):
    """Return a one-week forecast and its 95% prediction interval as integers."""
    row = pd.DataFrame(
        {
            "week_no": [week_no],
            "festival": [festival],
            "ad_spend_k": [ad_spend_k],
            "discount_pct": [discount_pct],
        }
    )
    prediction = results.get_prediction(row).summary_frame(alpha=0.05).iloc[0]
    return tuple(
        int(round(float(prediction[column])))
        for column in ["mean", "obs_ci_lower", "obs_ci_upper"]
    )


# AI-assisted (Codex), reviewed against the assignment specification and data.
def main(argv=None):
    """Fit, evaluate, and save the weekly order forecast chart."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default="data/weekly_orders.csv")
    args = parser.parse_args(argv)

    df = load_weekly(args.path)
    train, test = time_split(df, test_weeks=16)
    results = fit_model(train, formula=FORMULA)
    model_forecast = results.predict(test)
    baseline = baseline_forecast(train, test)
    no_festival_results = fit_model(train, formula=NO_FESTIVAL)

    print(f"Train weeks: {len(train)}, test weeks: {len(test)}")
    print(f"Test starts: {test['week_start'].iloc[0].date()}")
    print(f"R-squared: {results.rsquared:.3f}")
    print("Coefficients (95% confidence intervals):")
    print(coef_table(results).to_string())
    print(f"Test MAE: model {mae(test['orders'], model_forecast):.1f}, "
          f"baseline {mae(test['orders'], baseline):.1f}")
    print(f"Test MAPE: model {mape(test['orders'], model_forecast):.1f}%, "
          f"baseline {mape(test['orders'], baseline):.1f}%")
    print(
        "No-festival ad_spend_k coefficient: "
        f"{no_festival_results.params['ad_spend_k']:.3f}"
    )

    full_results = fit_model(df, formula=FORMULA)
    forecast, low, high = what_if(full_results, 107, 1, 25, 15)
    print(
        "Pongal 2026 forecast (week 107, festival=1, ad_spend_k=25, "
        f"discount_pct=15): {forecast} orders (95% prediction interval {low}–{high})"
    )

    output_dir = Path("out")
    output_dir.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(11, 5.5))
    plt.plot(df["week_start"], df["orders"], label="Actual orders", color="#29466f")
    plt.plot(
        test["week_start"], model_forecast,
        label="Model forecast (test weeks)", color="#d17b0f", linewidth=2
    )
    plt.plot(
        test["week_start"], baseline,
        label="8-week mean baseline", color="#388553", linestyle="--"
    )
    plt.axvline(test["week_start"].iloc[0], color="gray", linestyle=":")
    plt.title("Weekly orders: actuals and test-period forecasts")
    plt.xlabel("Week starting")
    plt.ylabel("Orders")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / "forecast.png", dpi=150)
    plt.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
