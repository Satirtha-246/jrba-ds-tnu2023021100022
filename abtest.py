"""Analyse Nesavu's August 2025 checkout experiment."""

import argparse
import math

import pandas as pd
from scipy import stats


# AI-assisted (Codex), reviewed against the assignment specification and data.
def load_experiment(path="data/experiment.csv"):
    """Load the visitor-level experiment CSV."""
    return pd.read_csv(path)


# AI-assisted (Codex), reviewed against the assignment specification and data.
def sample_size_per_group(p_base, mde, alpha=0.05, power=0.80):
    """Calculate the equal-sized sample needed per group for a proportion lift."""
    p1 = p_base
    p2 = p_base + mde
    p_bar = (p1 + p2) / 2
    z_a = stats.norm.ppf(1 - alpha / 2)
    z_b = stats.norm.ppf(power)
    numerator = z_a * math.sqrt(2 * p_bar * (1 - p_bar))
    numerator += z_b * math.sqrt(p1 * (1 - p1) + p2 * (1 - p2))
    return math.ceil((numerator / mde) ** 2)


# AI-assisted (Codex), reviewed against the assignment specification and data.
def srm_check(n_a, n_b):
    """Return the rounded chi-square p-value for a 50/50 sample-ratio check."""
    return round(float(stats.chisquare([n_a, n_b]).pvalue), 4)


# AI-assisted (Codex), reviewed against the assignment specification and data.
def _proportion_values(conv_a, n_a, conv_b, n_b):
    """Calculate unrounded pooled z-test and unpooled confidence interval values."""
    if n_a <= 0 or n_b <= 0:
        raise ValueError("Both groups must contain at least one user")
    rate_a = conv_a / n_a
    rate_b = conv_b / n_b
    diff = rate_b - rate_a
    pooled_rate = (conv_a + conv_b) / (n_a + n_b)
    pooled_se = math.sqrt(pooled_rate * (1 - pooled_rate) * (1 / n_a + 1 / n_b))
    z_value = diff / pooled_se
    p_value = 2 * stats.norm.sf(abs(z_value))
    unpooled_se = math.sqrt(
        rate_a * (1 - rate_a) / n_a + rate_b * (1 - rate_b) / n_b
    )
    return {
        "rate_a": rate_a,
        "rate_b": rate_b,
        "diff": diff,
        "z": z_value,
        "p_value": p_value,
        "ci_low": diff - 1.96 * unpooled_se,
        "ci_high": diff + 1.96 * unpooled_se,
    }


# AI-assisted (Codex), reviewed against the assignment specification and data.
def proportion_test(conv_a, n_a, conv_b, n_b):
    """Compare two conversion rates and return the requested rounded statistics."""
    values = _proportion_values(conv_a, n_a, conv_b, n_b)
    return {
        key: round(float(value), 3 if key == "z" else 4)
        for key, value in values.items()
    }


# AI-assisted (Codex), reviewed against the assignment specification and data.
def test_groups(df):
    """Return A/B user and conversion counts plus the B-versus-A z-test."""
    group_table = df.groupby("group").agg(
        users=("user_id", "count"), conversions=("converted", "sum")
    )
    group_table = group_table.reindex(["A", "B"], fill_value=0).astype(int)
    result = proportion_test(
        int(group_table.loc["A", "conversions"]),
        int(group_table.loc["A", "users"]),
        int(group_table.loc["B", "conversions"]),
        int(group_table.loc["B", "users"]),
    )
    return group_table, result


# AI-assisted (Codex), reviewed against the assignment specification and data.
def revenue_test(df):
    """Compare revenue per assigned user, including zero-revenue visitors."""
    revenue_a = df.loc[df["group"] == "A", "revenue"]
    revenue_b = df.loc[df["group"] == "B", "revenue"]
    test = stats.ttest_ind(revenue_b, revenue_a, equal_var=False)
    return {
        "mean_a": round(float(revenue_a.mean()), 2),
        "mean_b": round(float(revenue_b.mean()), 2),
        "t": round(float(test.statistic), 3),
        "p_value": round(float(test.pvalue), 4),
    }


# AI-assisted (Codex), reviewed against the assignment specification and data.
def segment_report(df, by="device"):
    """Return conversion comparisons per sorted segment with Bonferroni p-values."""
    segments = sorted(df[by].dropna().unique())
    rows = []
    for segment in segments:
        subset = df.loc[df[by] == segment]
        group_counts = subset.groupby("group").agg(
            users=("user_id", "count"), conversions=("converted", "sum")
        )
        group_counts = group_counts.reindex(["A", "B"], fill_value=0)
        users_a = int(group_counts.loc["A", "users"])
        users_b = int(group_counts.loc["B", "users"])
        conversions_a = int(group_counts.loc["A", "conversions"])
        conversions_b = int(group_counts.loc["B", "conversions"])
        result = _proportion_values(conversions_a, users_a, conversions_b, users_b)
        rows.append(
            {
                "segment": segment,
                "users_a": users_a,
                "users_b": users_b,
                "rate_a_pct": round(result["rate_a"] * 100, 2),
                "rate_b_pct": round(result["rate_b"] * 100, 2),
                "diff_pts": round(result["diff"] * 100, 2),
                "p_value": round(result["p_value"], 4),
                "p_bonferroni": round(
                    min(1.0, round(result["p_value"], 4) * len(segments)), 4
                ),
            }
        )
    if not rows:
        return pd.DataFrame(
            columns=[
                "users_a",
                "users_b",
                "rate_a_pct",
                "rate_b_pct",
                "diff_pts",
                "p_value",
                "p_bonferroni",
            ]
        ).rename_axis(by)
    return pd.DataFrame(rows).set_index("segment").rename_axis(by)


# AI-assisted (Codex), reviewed against the assignment specification and data.
def main(argv=None):
    """Print the check-yourself summary and device segment table."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default="data/experiment.csv")
    args = parser.parse_args(argv)
    df = load_experiment(args.path)

    group_table, conversion = test_groups(df)
    users_a = int(group_table.loc["A", "users"])
    users_b = int(group_table.loc["B", "users"])
    conversions_a = int(group_table.loc["A", "conversions"])
    conversions_b = int(group_table.loc["B", "conversions"])
    srm_p = srm_check(users_a, users_b)
    needed = sample_size_per_group(0.04, 0.008)
    revenue = revenue_test(df)

    print(f"Users: A {users_a}, B {users_b} (SRM p-value {srm_p:.4f})")
    print(f"Needed per group for a 0.8-point lift from 4%: {needed}")
    print(
        f"Conversion: A {conversion['rate_a'] * 100:.2f}%, "
        f"B {conversion['rate_b'] * 100:.2f}%, "
        f"lift {conversion['diff'] * 100:+.2f} points "
        f"(95% CI {conversion['ci_low'] * 100:+.2f} to "
        f"{conversion['ci_high'] * 100:+.2f})"
    )
    print(f"z = {conversion['z']:.3f}, p-value = {conversion['p_value']:.4f}")
    print(
        f"Revenue per user: A Rs {revenue['mean_a']:.2f}, "
        f"B Rs {revenue['mean_b']:.2f} "
        f"(Welch p-value {revenue['p_value']:.4f})"
    )

    table = segment_report(df, by="device")
    formatted = table.copy()
    for column in ["rate_a_pct", "rate_b_pct", "diff_pts"]:
        formatted[column] = formatted[column].map(lambda value: f"{value:.2f}")
    for column in ["p_value", "p_bonferroni"]:
        formatted[column] = formatted[column].map(lambda value: f"{value:.4f}")
    print(formatted.to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
