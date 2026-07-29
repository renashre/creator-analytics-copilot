import pandas as pd

df = pd.read_csv("youtube_data_enriched.csv")


def format_duration(seconds):
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    if minutes == 0:
        return f"{secs}s"
    return f"{minutes}m {secs}s"


def explain_video(row, channel_df):
    reasons = []

    # duration vs channel median
    median_duration = channel_df["duration_seconds"].median()
    if row["duration_seconds"] > median_duration * 1.5:
        reasons.append(
            f"is notably longer than this channel's typical video "
            f"({format_duration(row['duration_seconds'])} vs {format_duration(median_duration)} median)"
        )
    elif row["duration_seconds"] < median_duration * 0.5:
        reasons.append(
            f"is notably shorter than this channel's typical video "
            f"({format_duration(row['duration_seconds'])} vs {format_duration(median_duration)} median)"
        )

    # posting day
    day_stats = channel_df.groupby("day_of_week")["engagement_zscore"].mean()
    if row["day_of_week"] in day_stats.index and day_stats[row["day_of_week"]] > 0.15:
        reasons.append(
            f"was posted on {row['day_of_week']}, a historically strong day for this channel"
        )

    # posting hour
    hour_stats = channel_df.groupby("hour_of_day")["engagement_zscore"].mean()
    if row["hour_of_day"] in hour_stats.index and hour_stats[row["hour_of_day"]] > 0.15:
        reasons.append(
            f"was posted at {row['hour_of_day']}:00, a historically strong hour for this channel"
        )

    if not reasons:
        reasons.append(
            "doesn't match any single strong pattern we detected — its success may come "
            "from content/topic factors outside this analysis"
        )

    return reasons


# find each channel's top-performing video and explain it
for channel in df["channel"].unique():
    sub = df[df["channel"] == channel]
    top_video = sub.loc[sub["engagement_zscore"].idxmax()]

    print(f"\n=== {channel}: Top performer ===")
    print(f"Title: {top_video['title']}")
    print(f"Engagement z-score: {top_video['engagement_zscore']:.2f}")
    print("Why it likely succeeded:")
    for reason in explain_video(top_video, sub):
        print(f"  - This video {reason}")

