"""
Creator Analytics Copilot - Data Pull Script
Pulls video metadata + stats for 3 YouTube channels via YouTube Data API v3.
Outputs a single clean CSV ready for pandas analysis.

USAGE:
    1. Paste your API key below where it says YOUR_API_KEY
    2. Run: python pull_youtube_data.py
    3. Output: youtube_data.csv in the same folder
"""

import requests
import time
import re
import csv

# ============ CONFIG ============
import os
API_KEY = os.environ.get("YOUTUBE_API_KEY", "YOUR_API_KEY")
# <-- paste your key here

CHANNELS = {
    "Kevin Stratvert": "UUfJT_eYDTmDE-ovKaxVE1ig",
    "freeCodeCamp.org": "UU8butISFwT-Wl7EV0hUK0BQ",
    "Alex The Analyst": "UU7cs8q-gJRlGwj4A8OmCmXg",
}

VIDEOS_PER_CHANNEL = 150  # cap so we don't burn quota or wait forever
BASE_URL = "https://www.googleapis.com/youtube/v3"


# ============ STEP A: get video IDs from each uploads playlist ============
def get_video_ids(playlist_id, max_videos):
    video_ids = []
    page_token = None

    while len(video_ids) < max_videos:
        params = {
            "part": "contentDetails",
            "playlistId": playlist_id,
            "maxResults": 50,
            "key": API_KEY,
        }
        if page_token:
            params["pageToken"] = page_token

        resp = requests.get(f"{BASE_URL}/playlistItems", params=params)
        data = resp.json()

        if "error" in data:
            print(f"  ERROR: {data['error'].get('message')}")
            break

        items = data.get("items", [])
        for item in items:
            video_ids.append(item["contentDetails"]["videoId"])

        page_token = data.get("nextPageToken")
        if not page_token:
            break  # no more pages, channel exhausted

        time.sleep(0.1)  # be polite to the API

    return video_ids[:max_videos]


# ============ STEP B: get stats for video IDs (batched 50 at a time) ============
def get_video_stats(video_ids, channel_name):
    all_rows = []

    for i in range(0, len(video_ids), 50):
        batch = video_ids[i:i + 50]
        params = {
            "part": "snippet,statistics,contentDetails",
            "id": ",".join(batch),
            "key": API_KEY,
        }
        resp = requests.get(f"{BASE_URL}/videos", params=params)
        data = resp.json()

        if "error" in data:
            print(f"  ERROR: {data['error'].get('message')}")
            continue

        for item in data.get("items", []):
            snippet = item.get("snippet", {})
            stats = item.get("statistics", {})
            content = item.get("contentDetails", {})

            row = {
                "channel": channel_name,
                "video_id": item.get("id"),
                "title": snippet.get("title"),
                "published_at": snippet.get("publishedAt"),
                "duration_iso": content.get("duration"),
                "duration_seconds": parse_duration(content.get("duration", "")),
                "view_count": int(stats.get("viewCount", 0)),
                "like_count": int(stats.get("likeCount", 0)),
                "comment_count": int(stats.get("commentCount", 0)),  # missing if comments disabled -> defaults to 0
            }
            all_rows.append(row)

        time.sleep(0.1)

    return all_rows


# ============ HELPER: parse ISO 8601 duration (e.g. PT15M33S) to seconds ============
def parse_duration(iso_duration):
    if not iso_duration:
        return 0
    match = re.match(
        r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso_duration
    )
    if not match:
        return 0
    hours = int(match.group(1) or 0)
    minutes = int(match.group(2) or 0)
    seconds = int(match.group(3) or 0)
    return hours * 3600 + minutes * 60 + seconds


# ============ MAIN ============
def main():
    if API_KEY == "YOUR_API_KEY":
        print("!! Paste your actual API key into API_KEY before running.")
        return

    all_data = []

    for channel_name, playlist_id in CHANNELS.items():
        print(f"Pulling video IDs for {channel_name}...")
        video_ids = get_video_ids(playlist_id, VIDEOS_PER_CHANNEL)
        print(f"  Found {len(video_ids)} videos.")

        print(f"  Pulling stats...")
        rows = get_video_stats(video_ids, channel_name)
        print(f"  Got stats for {len(rows)} videos.")

        all_data.extend(rows)

    if not all_data:
        print("No data pulled — check your API key and quota.")
        return

    # write to CSV
    fieldnames = list(all_data[0].keys())
    with open("youtube_data.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_data)

    print(f"\nDone. Wrote {len(all_data)} rows to youtube_data.csv")


if __name__ == "__main__":
    main()
