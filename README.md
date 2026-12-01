# こすぎニュース

武蔵小杉・川崎市中原区まわりのニュース、行政のお知らせ、開店やイベント、Bluesky の投稿を毎朝自動で集めて、地図つきで見られるページです。

- 毎朝7時ごろ（日本時間）に GitHub Actions が `build_feed.py` を実行し、`feed.json` を更新して GitHub Pages に公開します。
- 手動で更新したいときは、Actions タブの「毎朝の更新」→「Run workflow」。

## ファイル
- `index.html` … ページ本体（リスト表示と地図表示）
- `feed.json` … 記事データ（自動更新）
- `build_feed.py` … Googleニュース RSS と Bluesky 公開APIから記事を集める
- `geo_assign.py`, `places.json` … 記事の見出しから場所を推測して地図に置く
- `map-detail.json` … 武蔵小杉駅周辺の詳細地図

地図データ © OpenStreetMap contributors (ODbL)
