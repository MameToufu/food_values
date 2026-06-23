# 米価格ダッシュボード

Cloudflare Pages 向けの静的ダッシュボードです。

## ローカルプレビュー

```bash
python3 -m http.server 8787 --directory outputs/rice-dashboard
```

`http://localhost:8787` を開いて確認します。

## Cloudflare Pages

デプロイ対象の静的ディレクトリには `outputs/rice-dashboard` を指定します。V1 の静的プロトタイプではビルドコマンドは不要です。

公開アプリは `/data/*.json` 配下のファイルだけを読み込みます。e-Stat API を直接呼び出さないため、`E_STAT_APP_ID` は公開されません。

GitHub 連携で運用する場合は、Production branch に `main`、Build output directory に `outputs/rice-dashboard` を指定します。`feature/*` ブランチや Pull Request は Cloudflare Pages の preview deploy として表示確認します。
