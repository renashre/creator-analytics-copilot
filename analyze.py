import pandas as pd

df = pd.read_csv("youtube_data.csv")

# convert published_at to real datetime
df["published_at"] = pd.to_datetime(df["published_at"])

# derive day of week and hour (in UTC, since that's what the API returns)
df["day_of_week"] = df["published_at"].dt.day_name()
df["hour_of_day"] = df["published_at"].dt.hour

# derive engagement rate as your completion-rate proxy
df["engagement_rate"] = (df["like_count"] + df["comment_count"]) / df["view_count"]

print(df.shape)
print(df.head())
print(df.isnull().sum())

print(df.groupby("channel")["duration_seconds"].describe())
print(df.groupby("day_of_week").size())
print(df.groupby("channel")["engagement_rate"].describe())
