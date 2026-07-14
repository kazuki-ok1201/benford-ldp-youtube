"""自民党公式YouTubeチャンネル（LDPchannel）の全公開動画の視聴回数を取得する。

実行方法:
    export YOUTUBE_API_KEY="あなたのAPIキー"
    python youtube.py

出力: LDP_views.csv (title, views)
"""

import json
import os
import sys
import time
from urllib import parse, request

import pandas as pd

API_KEY = os.environ.get("YOUTUBE_API_KEY", "")
CHANNEL_ID = "UCQVGAwZGA9jrH2XF7feK2xQ"  # LDPchannel
OUTPUT = "LDP_views.csv"

BASE = "https://www.googleapis.com/youtube/v3/"


def call_api(endpoint, **params):
    """YouTube Data API v3 を呼び出して JSON を返す。"""
    params["key"] = API_KEY
    url = BASE + endpoint + "?" + parse.urlencode(params)
    with request.urlopen(url) as response:
        return json.load(response)


def get_uploads_playlist_id(channel_id):
    """チャンネルの「アップロード済み動画」プレイリストIDを取得する。"""
    data = call_api("channels", part="contentDetails", id=channel_id)
    return data["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]


def get_video_ids(playlist_id):
    """プレイリスト内の全動画IDを取得する（50件ずつページング）。"""
    video_ids = []
    next_page = None

    while True:
        params = {
            "part": "contentDetails",
            "playlistId": playlist_id,
            "maxResults": 50,
        }
        if next_page:
            params["pageToken"] = next_page

        data = call_api("playlistItems", **params)
        video_ids += [item["contentDetails"]["videoId"] for item in data["items"]]

        next_page = data.get("nextPageToken")
        if next_page is None:
            return video_ids


def get_video_stats(video_ids):
    """動画IDからタイトルと視聴回数を取得する（50件ずつまとめて問い合わせ）。"""
    records = []

    for i in range(0, len(video_ids), 50):
        data = call_api(
            "videos",
            part="snippet,statistics",
            id=",".join(video_ids[i:i + 50]),
        )
        for item in data["items"]:
            records.append({
                "title": item["snippet"]["title"],
                "views": int(item["statistics"].get("viewCount", 0)),
            })

    return records


def main():
    if not API_KEY:
        sys.exit("環境変数 YOUTUBE_API_KEY を設定してください。")

    playlist_id = get_uploads_playlist_id(CHANNEL_ID)
    print(f"uploads playlist: {playlist_id}")

    video_ids = get_video_ids(playlist_id)
    print(f"動画数: {len(video_ids)}")

    records = get_video_stats(video_ids)
    print(f"取得件数: {len(records)}")

    pd.DataFrame(records).to_csv(OUTPUT, index=False)
    print(f"取得日時: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{OUTPUT} に保存しました。")


if __name__ == "__main__":
    main()
