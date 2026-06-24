# 米価格ダッシュボード

Cloudflare Pages 向けの静的ダッシュボードです。UI は `apps/rice-dashboard` の React/Vite ソースから生成します。

## ローカルプレビュー

React 開発サーバーで確認する場合:

```bash
cd apps/rice-dashboard
npm ci
npm run dev
```

ビルド済み静的ファイルで確認する場合:

```bash
cd apps/rice-dashboard
npm run build
cd ../..
python3 -m http.server 8787 --directory outputs/rice-dashboard
```

`http://localhost:8787` を開いて確認します。

## Cloudflare Pages

デプロイ対象の静的ディレクトリには `outputs/rice-dashboard` を指定します。

公開アプリは `/data/*.json` 配下のファイルだけを読み込みます。e-Stat API を直接呼び出さないため、`E_STAT_APP_ID` は公開されません。

GitHub 連携で運用する場合は、Production branch に `main`、Build command に `cd apps/rice-dashboard && npm ci && npm run build`、Build output directory に `outputs/rice-dashboard` を指定します。`feature/*` ブランチや Pull Request は Cloudflare Pages の preview deploy として表示確認します。

## 公開 JSON

`data/manifest.json` が schema version、取得元、年範囲、件数、関連ファイルを示します。`data/prices.annual.json` は都道府県代表地点を中心とした年平均価格の明細、`data/items.json` は対象品目、`data/prefectures.json` は都道府県マスタ、`data/representative_areas.json` は代表地点履歴です。

`assets/*.js` と `assets/*.css` は `apps/rice-dashboard` から生成した React/Vite のビルド成果物です。当面は Cloudflare Pages の公開ディレクトリ運用に合わせて Git 追跡を継続します。レビュー時は `apps/rice-dashboard/src/**` のソース変更と、生成物の差分を分けて確認してください。

価格は都道府県全体平均ではなく、都道府県代表地点の小売価格です。画面上の平均値は 47 都道府県代表地点の単純平均として扱い、人口加重平均や全国統計値として扱わないでください。欠損価格は JSON 上で `null`、単位は各行の `unit` に保持します。

このディレクトリには e-Stat API キーを含めません。データ利用時はコードライセンスとは別に e-Stat 由来データの利用条件を確認してください。
