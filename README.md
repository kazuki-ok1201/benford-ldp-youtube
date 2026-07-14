# benford-ldp-youtube

自民党公式YouTubeチャンネル（LDPchannel）の全公開動画の視聴回数を取得し、ベンフォードの法則との適合を検証するためのデータとスクリプト。

## データ

- `LDP_views.csv` — 取得済みデータ（N = 6,299 本）
  - `title` : 動画タイトル
  - `views` : 視聴回数（viewCount）
- 取得日時: **2026年7月14日 14:33（JST）**
- 対象チャンネル: LDPchannel（channelId: `UCQVGAwZGA9jrH2XF7feK2xQ`）

視聴回数は日々変化するため、スクリプトを再実行した結果は上記CSVと完全には一致しない。分布そのものを再現する場合は `LDP_views.csv` をそのまま使うこと。

## 再現手順

### 1. データをそのまま使う場合

`LDP_views.csv` をダウンロードし、`views` 列を集計する。

### 2. 自分で取得し直す場合

1. [Google Cloud Console](https://console.cloud.google.com/) でプロジェクトを作成し、**YouTube Data API v3** を有効化する
2. 「認証情報」から API キーを発行する
3. 以下を実行する

```bash
pip install pandas
export YOUTUBE_API_KEY="発行したAPIキー"
python youtube.py
```

`LDP_views.csv` が出力される。

## 取得の流れ

1. `channels.list` でチャンネルの「アップロード済み動画」プレイリストIDを取得
2. `playlistItems.list` でプレイリスト内の全動画IDを取得（50件ずつページング）
3. `videos.list` で各動画のタイトルと視聴回数を取得（50件ずつまとめて問い合わせ）

## 注意

- 視聴回数が 0 の動画（14件）は先頭桁が定義できないため、ベンフォード分析からは除外している（N = 6,285）。
- API の1日あたりの割り当て（quota）に注意。全件取得で概ね 130 ユニット程度を消費する。
