"""Clean and summarize the 2025 Nesavu order export."""

import argparse
import sqlite3
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


RAW_COLUMNS = [
    "order_id",
    "order_date",
    "customer_id",
    "state",
    "zone",
    "category",
    "quantity",
    "unit_price",
    "payment",
    "courier",
    "delivered_late",
    "returned",
]
ZONES = ["Tamil Nadu", "Other South", "Rest of India"]


# AI-assisted (Codex), reviewed against the task specification and source data.
def load_raw(path):
    """Read every CSV value as text without treating empty strings as NA."""
    return pd.read_csv(path, dtype=str, keep_default_na=False)


# AI-assisted (Codex), reviewed against the task specification and source data.
def clean_orders(raw):
    """Apply R1–R8 to a copy and return the clean order table."""
    clean = raw.copy(deep=True)
    clean = clean.loc[:, RAW_COLUMNS].copy()

    # R1: trim every text field before any other cleaning.
    for column in clean.columns:
        clean[column] = clean[column].str.strip()

    # R2: normalize category and payment labels.
    clean["category"] = clean["category"].str.title()
    clean["payment"] = clean["payment"].str.upper()

    # R3: remove currency text and separators, then store whole-rupee prices.
    price_text = clean["unit_price"].str.replace(r"(?i)rs\.?\s*", "", regex=True)
    price_text = price_text.str.replace(",", "", regex=False)
    clean["unit_price"] = pd.to_numeric(price_text, errors="raise").astype(int)

    # R4: accept the two documented date formats without ambiguous inference.
    dates = pd.Series(pd.NaT, index=clean.index, dtype="datetime64[ns]")
    iso_mask = clean["order_date"].str.fullmatch(r"\d{4}-\d{2}-\d{2}")
    dates.loc[iso_mask] = pd.to_datetime(
        clean.loc[iso_mask, "order_date"], format="%Y-%m-%d", errors="raise"
    )
    dmy_mask = ~iso_mask
    dates.loc[dmy_mask] = pd.to_datetime(
        clean.loc[dmy_mask, "order_date"], format="%d-%m-%Y", errors="raise"
    )
    clean["order_date"] = dates

    # R5: convert the documented yes/no labels to binary integer flags.
    for column in ["delivered_late", "returned"]:
        flag = clean[column].str.casefold().map({"yes": 1, "no": 0})
        if flag.isna().any():
            raise ValueError(f"Unexpected yes/no value in {column}")
        clean[column] = flag.astype(int)

    # R6: retain the first export row for each order identifier.
    clean = clean.drop_duplicates(subset="order_id", keep="first").copy()

    # R7: discard blank, non-whole, zero, and negative quantities.
    quantity = pd.to_numeric(clean["quantity"], errors="coerce")
    valid_quantity = quantity.notna() & quantity.ge(1) & quantity.mod(1).eq(0)
    clean = clean.loc[valid_quantity].copy()
    clean["quantity"] = quantity.loc[valid_quantity].astype(int)

    # R8: add integer revenue and restore the required column order and index.
    clean["revenue"] = (clean["quantity"] * clean["unit_price"]).astype(int)
    return clean[RAW_COLUMNS + ["revenue"]].reset_index(drop=True)


# AI-assisted (Codex), reviewed against the task specification and source data.
def kpis(df):
    """Return the seven requested order and customer metrics."""
    orders = len(df)
    customers = int(df["customer_id"].nunique())
    customer_order_counts = df.groupby("customer_id").size()
    repeat_customers = int(customer_order_counts.ge(2).sum())
    return {
        "orders": orders,
        "customers": customers,
        "revenue": int(df["revenue"].sum()),
        "aov": round(int(df["revenue"].sum()) / orders, 2) if orders else 0.0,
        "repeat_customer_pct": round(100 * repeat_customers / customers, 1)
        if customers
        else 0.0,
        "late_pct": round(100 * int(df["delivered_late"].sum()) / orders, 1)
        if orders
        else 0.0,
        "return_pct": round(100 * int(df["returned"].sum()) / orders, 1)
        if orders
        else 0.0,
    }


# AI-assisted (Codex), reviewed against the task specification and source data.
def late_rate_table(df):
    """Return courier late-delivery percentages by zone and overall."""
    grouped = df.pivot_table(
        index="courier", columns="zone", values="delivered_late", aggfunc="mean"
    )
    grouped = grouped.reindex(columns=ZONES)
    grouped["All"] = df.groupby("courier")["delivered_late"].mean()
    return (grouped.mul(100).round(1).sort_index().rename_axis("courier"))


# AI-assisted (Codex), reviewed against the task specification and source data.
def run_queries(df):
    """Run the named queries from queries.sql on an in-memory SQLite table."""
    query_path = Path(__file__).with_name("queries.sql")
    query_text = query_path.read_text(encoding="utf-8")
    named_queries = {}
    for section in query_text.split("-- name:")[1:]:
        name, sql = section.strip().split("\n", 1)
        named_queries[name.strip()] = sql.strip()

    sql_df = df.copy()
    sql_df["order_date"] = sql_df["order_date"].dt.strftime("%Y-%m-%d")
    connection = sqlite3.connect(":memory:")
    try:
        sql_df.to_sql("orders", connection, index=False, if_exists="replace")
        return {
            name: pd.read_sql_query(sql, connection)
            for name, sql in named_queries.items()
        }
    finally:
        connection.close()


# AI-assisted (Codex), reviewed against the task specification and source data.
def main(argv=None):
    """Print the six required lines and write the clean CSV and charts."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", default="data/orders.csv")
    args = parser.parse_args(argv)

    raw = load_raw(args.path)
    clean = clean_orders(raw)
    stats = kpis(clean)
    output_dir = Path("out")
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Raw rows: {len(raw)}")
    print(f"Clean rows: {stats['orders']}")
    print(f"Revenue: Rs {stats['revenue']}")
    print(f"Average order value: Rs {stats['aov']:.2f}")
    print(f"Repeat customers: {stats['repeat_customer_pct']:.1f}%")
    print(f"Late deliveries: {stats['late_pct']:.1f}%")

    csv_df = clean.copy()
    csv_df["order_date"] = csv_df["order_date"].dt.strftime("%Y-%m-%d")
    csv_df.to_csv(output_dir / "orders_clean.csv", index=False)

    query_results = run_queries(clean)
    monthly = query_results["monthly_summary"]
    plt.figure(figsize=(10, 5))
    plt.bar(monthly["month"], monthly["revenue"], color="#29466f")
    plt.title("Revenue by month")
    plt.xlabel("Month")
    plt.ylabel("Revenue (Rs)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(output_dir / "monthly_revenue.png", dpi=150)
    plt.close()

    rates = late_rate_table(clean)
    axis = rates.plot(kind="bar", figsize=(10, 5))
    axis.set_title("Late deliveries by courier and zone")
    axis.set_xlabel("Courier")
    axis.set_ylabel("Late deliveries (%)")
    axis.set_ylim(0, rates.values.max() * 1.15)
    for container in axis.containers:
        axis.bar_label(container, fmt="%.1f%%", padding=3, fontsize=9)
    axis.legend(title="Zone")
    plt.xticks(rotation=0)
    plt.tight_layout()
    plt.savefig(output_dir / "late_by_courier.png", dpi=150)
    plt.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
