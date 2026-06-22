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

```bash
uvx ruff check .
uvx ruff format --check .
uvx pyright
uvx --from "bandit[toml]" bandit -c pyproject.toml -r scripts work/rice_price_api
python3 scripts/check_secrets.py
python3 -m unittest discover -s work/rice_price_api/tests -v
```

取得スクリプトは raw データディレクトリ配下に `validation_errors.json` も出力します。
