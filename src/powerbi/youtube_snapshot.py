# CODE:33  Step 7.7 - save a dated snapshot of a YouTube channel, 20 videos and their comments
"""Set the key first (never write it in a file): $env:YOUTUBE_API_KEY = "..."
Usage: python youtube_snapshot.py <channel handle, for example @name> <output folder>
Commenter names are not saved. TextBlob understands English only, so Urdu and Roman Urdu comments usually score 0."""
import os
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests
from textblob import TextBlob

API = "https://www.googleapis.com/youtube/v3/"


def get(path, **params):
    r = requests.get(API + path, params={**params, "key": os.environ["YOUTUBE_API_KEY"]}, timeout=30)
    return r.status_code, r.json()


def must(path, **params):
    code, data = get(path, **params)
    if code != 200:                                   # the web address is not printed, because it contains the key
        raise SystemExit(f"YouTube error {code}: {data.get('error', {}).get('message', '')}")
    return data


def main(handle, folder):
    now = datetime.now(); stamp = now.strftime("%Y-%m-%d_%H%M"); taken = now.strftime("%Y-%m-%d %H:%M")
    out = Path(folder); out.mkdir(parents=True, exist_ok=True)
    found = must("channels", part="snippet,statistics,contentDetails", forHandle=handle).get("items")
    if not found:
        raise SystemExit("Channel not found: " + handle)
    c = found[0]
    channel = pd.DataFrame([{"snapshot": taken, "channel": c["snippet"]["title"], "subscribers": c["statistics"].get("subscriberCount"),
                             "views": c["statistics"].get("viewCount"), "videos": c["statistics"].get("videoCount")}])
    items = must("playlistItems", part="contentDetails", playlistId=c["contentDetails"]["relatedPlaylists"]["uploads"], maxResults=20)["items"]
    ids = [i["contentDetails"]["videoId"] for i in items]
    videos = pd.DataFrame([{"snapshot": taken, "video_id": v["id"], "link": "https://www.youtube.com/watch?v=" + v["id"], "title": v["snippet"]["title"],
        "published": v["snippet"]["publishedAt"][:10], "views": int(v["statistics"].get("viewCount", 0)), "likes": int(v["statistics"].get("likeCount", 0)),
        "comments": int(v["statistics"].get("commentCount", 0))} for v in must("videos", part="snippet,statistics", id=",".join(ids))["items"]])
    rows, skipped = [], 0
    for vid in ids:
        code, data = get("commentThreads", part="snippet", videoId=vid, maxResults=50, textFormat="plainText")
        if code != 200:                               # usually 403: comments are turned off
            skipped += 1; continue
        for t in data["items"]:
            s = t["snippet"]["topLevelComment"]["snippet"]; m = TextBlob(s["textDisplay"]).sentiment
            rows.append({"snapshot": taken, "video_id": vid, "date": s["publishedAt"][:10], "comment": s["textDisplay"], "polarity": round(m.polarity, 3),
                "subjectivity": round(m.subjectivity, 3), "sentiment": "Positive" if m.polarity > 0.05 else "Negative" if m.polarity < -0.05 else "Neutral",
                "opinion_type": "Opinion" if m.subjectivity >= 0.5 else "Fact-like"})
    comments = pd.DataFrame(rows, columns=["snapshot", "video_id", "date", "comment", "polarity", "subjectivity", "sentiment", "opinion_type"])
    for name, t in {"channel": channel, "videos": videos, "comments": comments}.items():
        t.to_csv(out / f"youtube_{name}_{stamp}.csv", index=False, encoding="utf-8-sig")
    if len(comments):
        check = comments.sample(min(20, len(comments)), random_state=7)[["comment", "sentiment"]].rename(columns={"sentiment": "textblob_label"})
        check["my_label"] = ""; check.to_csv(out / f"label_20_comments_{stamp}.csv", index=False, encoding="utf-8-sig")
    print(f"Videos: {len(videos)} | Comments: {len(comments)} | Videos skipped: {skipped} | Saved in {out}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
