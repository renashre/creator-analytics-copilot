import pandas as pd

df = pd.read_csv("youtube_data_enriched.csv")

# per-channel: which day/hour combos show above-baseline engagement?
for channel in df["channel"].unique():
    sub = df[df["channel"] == channel]
    print(f"\n=== {channel} ===")
    print("By day of week (mean z-score, count):")
    print(sub.groupby("day_of_week")["engagement_zscore"].agg(["mean", "count"]).sort_values("mean", ascending=False))
    print("\nBy hour of day (mean z-score, count):")
    print(sub.groupby("hour_of_day")["engagement_zscore"].agg(["mean", "count"]).sort_values("mean", ascending=False))


MIN_SAMPLE = 10

print("\n\n=== FILTERED RECOMMENDATIONS (min sample size = {}) ===".format(MIN_SAMPLE))
for channel in df["channel"].unique():
    sub = df[df["channel"] == channel]
    
    day_stats = sub.groupby("day_of_week")["engagement_zscore"].agg(["mean", "count"])
    day_stats = day_stats[day_stats["count"] >= MIN_SAMPLE].sort_values("mean", ascending=False)
    
    hour_stats = sub.groupby("hour_of_day")["engagement_zscore"].agg(["mean", "count"])
    hour_stats = hour_stats[hour_stats["count"] >= MIN_SAMPLE].sort_values("mean", ascending=False)
    
    print(f"\n=== {channel} ===")
    print("Trustworthy days:\n", day_stats)
    print("\nTrustworthy hours:\n", hour_stats)