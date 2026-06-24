# 米価格ダッシュボード v2.0 フロントエンド

React、Vite、TypeScript で実装した米価格ダッシュボードのフロントエンドです。

## データ参照

アプリは実行時に次の公開 JSON を読み込みます。

- `/data/manifest.json`
- `/data/items.json`
- `/data/prefectures.json`
- `/data/prices.annual.json`

JSON の正本はリポジトリルートの `outputs/rice-dashboard/data` です。開発サーバーもこのディレクトリを参照するため、`public/data` へのコピーは不要です。

## 開発

```bash
cd apps/rice-dashboard
npm ci
npm run dev
```

`http://localhost:3000` を開いて確認します。

## ビルド

```bash
cd apps/rice-dashboard
npm run build
```

ビルド成果物は `outputs/rice-dashboard` に出力されます。ビルド前に古い UI 成果物を削除しますが、`data/`、`_headers`、`README.md` は保持します。

## 検証

```bash
npm run lint
npm run typecheck
npm test
npm run build
npm run test:e2e
```

`lint` は ESLint を実行し、警告も失敗として扱います。`typecheck` は TypeScript の `tsc --noEmit` です。`test:e2e` はビルド済みの `outputs/rice-dashboard` を Vite preview で配信し、Playwright で主要操作を確認します。初回や CI では事前に `npx playwright install chromium` が必要です。

React/Vite/TypeScript のコードを作成・更新した場合は、提出前に少なくとも `npm run lint` と `npm run typecheck` を実行し、ESLint の警告を 0 件まで修正してください。自動修正を試す場合は `npm run lint:fix` を使えます。

リポジトリ全体の標準チェックはルートで次を実行します。

```bash
python3 scripts/check_quality.py
```
