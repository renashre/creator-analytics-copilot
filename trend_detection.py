import pandas as pd

# load the data
df = pd.read_csv("youtube_data.csv")
df["published_at"] = pd.to_datetime(df["published_at"])
df["day_of_week"] = df["published_at"].dt.day_name()
df["hour_of_day"] = df["published_at"].dt.hour
df["engagement_rate"] = (df["like_count"] + df["comment_count"]) / df["view_count"]

# bucket duration into readable categories
def duration_bucket(seconds):
    if seconds < 300:
        return "Under 5 min"
    elif seconds < 1200:
        return "5-20 min"
    elif seconds < 3600:
        return "20-60 min"
    else:
        return "60+ min"

df["duration_bucket"] = df["duration_seconds"].apply(duration_bucket)

# normalize engagement per channel (z-score within each channel)
# this lets us compare "over/under-performing for THIS channel" instead of
# accidentally just measuring which channel is bigger
df["engagement_zscore"] = df.groupby("channel")["engagement_rate"].transform(
    lambda x: (x - x.mean()) / x.std()
)

# trend detection: does duration bucket correlate with normalized engagement?
trend = df.groupby("duration_bucket")["engagement_zscore"].agg(["mean", "count"]).sort_values("mean", ascending=False)
print("=== Engagement by duration bucket (channel-normalized) ===")
print(trend)

# per-channel day-of-week breakdown (not aggregated across channels!)
print("\n=== Posting day by channel ===")
print(df.groupby(["channel", "day_of_week"]).size().unstack(fill_value=0))

# save the enriched dataframe so later scripts (posting time, explain-why) can reuse it
df.to_csv("youtube_data_enriched.csv", index=False)
print("\nSaved enriched data to youtube_data_enriched.csv")