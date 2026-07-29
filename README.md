
# Creator Analytics Copilot

**AI-powered analytics dashboard that helps YouTube creators understand what drives video performance.**

## Problem Statement

Creators are expected to produce more content, faster, across more formats than ever — but most lack accessible, statistically rigorous tools to understand *why* certain videos succeed. Existing analytics dashboards show raw numbers (views, likes) without context: is this video actually over-performing for this channel, or is it just a big channel? Is "post more on Tuesdays" a real pattern, or a coincidence from a small sample? Creators are left guessing.

## Solution

Creator Analytics Copilot pulls a channel's real upload history via the YouTube Data API and runs three analyses, each designed to surface a genuine, defensible insight rather than a vanity metric:

1. **Trend Detection** — compares engagement across video-length buckets, normalized per-channel (z-score) so we're comparing each video fairly against its own channel's baseline rather than accidentally measuring channel size.
2. **Posting Time Recommendation** — surfaces the best days/hours to post per channel, filtered to only show combinations backed by a minimum sample size, so recommendations are statistically trustworthy rather than noise from 1-2 videos.
3. **Explain Success** — for any video, generates a plain-language explanation of which factors (length, posting day, posting hour) likely contributed to its performance relative to the channel's own history.

## AI Approach & Architecture

- **Data ingestion**: YouTube Data API v3 (`channels`, `playlistItems`, `videos` endpoints) pulls ~150 videos per channel across 3 target channels (Kevin Stratvert, freeCodeCamp.org, Alex The Analyst), capturing views, likes, comments, duration, and publish timestamp.
- **Analysis layer**: pandas for cleaning and feature engineering — ISO 8601 duration parsing, day-of-week/hour extraction, and a per-channel z-score normalization of an engagement-rate proxy (likes + comments / views), which corrects for the fact that raw engagement rate isn't comparable across channels of different sizes.
- **Explanation engine**: a rule-based system that compares a given video's length, posting day, and posting hour against its channel's own historical baseline, and generates natural-language reasoning — deliberately transparent and auditable rather than a black-box prediction.
- **Interface**: Streamlit, with channel selection, tabbed navigation across the three features, and interactive charts (matplotlib).

## Selected Challenge Theme

**Creative Industries** — this tool acts as a creative partner for content creators, helping bridge the gap between raw performance data and actionable creative/strategic decisions.

## How IBM Bob Was Used

[Fill in specifics here — e.g., "Used Bob's Plan mode to scaffold the Streamlit app structure before implementation, Ask mode to understand [specific thing], Code mode to implement [specific feature], and it helped debug [specific bug]." Be concrete — this is explicitly scored by judges.]

## Live Demo

- **App**: https://creator-analytics-copilot.streamlit.app/ 
- **Demo video**: [link once recorded]

## Key Findings (Example Insights)

- Long-form content (60+ minutes) showed meaningfully *higher* normalized engagement than short-form content across all three channels analyzed — the opposite of the "shorter is better" assumption often made about content strategy, likely reflecting the more invested audience that in-depth technical education attracts.
- Alex The Analyst's most-used posting day (Tuesday, 110 of 150 videos) is actually *not* their best-performing day — Thursday shows meaningfully higher engagement despite being used far less often, a pattern the creator likely wouldn't discover without this kind of analysis.

## Future Work

- Extend to TikTok, Instagram, and newsletter platforms
- Thumbnail/title optimization suggestions
- Viral score prediction
- A/B testing suggestions for posting strategy