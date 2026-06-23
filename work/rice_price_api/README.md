# 米価格 API 取得パイプライン

このパイプラインは e-Stat の統計表 `0003420453` を取得し、品目コード `01001` と `01002` を検証したうえで、Cloudflare Pages で配信できる JSON を `outputs/rice-dashboard/data` に出力します。

## 取得

`.env.example` をプロジェクト直下の `.env` にコピーし、e-Stat のアプリ ID を設定してください。`.env` は Git 管理対象にしません。

```env
E_STAT_APP_ID=your-estat-app-id
```

取得を実行します。

```bash
python3 work/rice_price_api/fetch_estat.py
```

スクリプトは以下のファイルを出力します。

- `work/rice_price_api/data/raw/meta_0003420453.json`
- `work/rice_price_api/data/raw/item_validation.json`
- `work/rice_price_api/data/raw/stats_0003420453_<item>_pageNNN.json`
- `outputs/rice-dashboard/data/manifest.json`
- `outputs/rice-dashboard/data/items.json`
- `outputs/rice-dashboard/data/prefectures.json`
- `outputs/rice-dashboard/data/representative_areas.json`
- `outputs/rice-dashboard/data/prices.annual.json`
- サイズ確認用の gzip コピー

## 検証

標準の品質チェックは以下のコマンドに集約しています。

```bash
python3 scripts/check_quality.py
```

Ruff の自動修正と format を実行してから、Pyright、シークレット検査、既存テストまで確認する場合は以下を使います。

```bash
python3 scripts/check_quality.py --fix
```

静的解析は Ruff と Pyright に集約しています。Bandit は Ruff の `S` ルールへ移行し、単独ツールとしては実行しません。

初回のみ Git hooks を有効化してください。以後は通常の `git commit` 時に、標準品質チェックとコミットメッセージ形式チェックが自動実行されます。

```bash
python3 scripts/install_hooks.py
```

取得スクリプトは raw データディレクトリ配下に `validation_errors.json` も出力します。

## 公開運用

データ更新は `feature/<内容>` ブランチで実行し、生成された `outputs/rice-dashboard/data` 配下の公開データを含めてコミットします。`python3 scripts/check_quality.py` が成功した状態で Pull Request を作成し、CI 成功後に `main` へマージします。

Cloudflare Pages は `main` を本番デプロイ元として扱うため、`main` へマージされた公開データが本番サイトへ反映されます。
