# 米価格 API 取得パイプライン

このパイプラインは e-Stat の統計表 `0003420453` を取得し、品目コード `01001` と `01002` を検証したうえで、Cloudflare Pages で配信できる JSON を `outputs/rice-dashboard/data` に出力します。

`config.example.json` の `primary_item_codes` は、対象品目のうち主要確認対象として扱う品目コードです。公開 JSON の `items[].is_primary_target` に反映され、対象品目の検証状況を区別するために使います。表示対象そのものは既存互換のため `dashboard_item_name_keywords` も併用していますが、キーワード判定には誤検出リスクがあります。

## 取得

`.env.example` をプロジェクト直下の `.env` にコピーし、e-Stat のアプリ ID を設定してください。`.env` は Git 管理対象にしません。

```env
E_STAT_APP_ID=your-estat-app-id
```

取得を実行します。

```bash
python3 work/rice_price_api/fetch_estat.py
```

`raw_dir` と `public_dir` が相対パスの場合、実行時のカレントディレクトリではなくリポジトリルート基準で解決します。別ディレクトリから実行しても、既定では `work/rice_price_api/data/raw` と `outputs/rice-dashboard/data` を使います。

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

公開 JSON を書き出す前に payload 検証を実行します。検証エラーがある場合、`outputs/rice-dashboard/data` は更新せず、`work/rice_price_api/data/raw/validation_errors.json` にエラーを残して終了します。成功時は一時ディレクトリへ JSON を生成してから公開ディレクトリへ反映します。

## 検証

標準の品質チェックは以下のコマンドに集約しています。

```bash
python3 scripts/check_quality.py
```

Ruff の自動修正と format を実行してから、Pyright、シークレット検査、既存テスト、React フロントエンドの検証まで確認する場合は以下を使います。

```bash
python3 scripts/check_quality.py --fix
```

pre-commit と同じ軽量チェックは以下です。Python 側の軽量チェックに加えて、React/Vite/TypeScript 側の ESLint 警告ゼロ確認と TypeScript 型チェックも実行します。

```bash
python3 scripts/check_quality.py --fast
```

Python の静的解析は Ruff と Pyright に集約しています。Bandit は Ruff の `S` ルールへ移行し、単独ツールとしては実行しません。React/Vite/TypeScript の静的解析は `apps/rice-dashboard` の ESLint と `tsc --noEmit` で実行し、ESLint の警告も失敗として扱います。

初回のみ Git hooks を有効化してください。以後は通常の `git commit` 時に、軽量品質チェックとコミットメッセージ形式チェックが自動実行されます。React/Vite/TypeScript のコードを変更した場合も、pre-commit で ESLint 警告ゼロと TypeScript 型チェックを確認します。既存の `core.hooksPath` がある場合は上書きしないため、必要な場合だけ `--force` を付けます。

```bash
python3 scripts/install_hooks.py
```

取得スクリプトは raw データディレクトリ配下に `validation_errors.json` も出力します。

## 公開運用

データ更新は `feature/<内容>` ブランチで実行し、生成された `outputs/rice-dashboard/data` 配下の公開データを含めてコミットします。`python3 scripts/check_quality.py` が成功した状態で Pull Request を作成し、CI 成功後に `main` へマージします。

Cloudflare Pages は `main` を本番デプロイ元として扱うため、`main` へマージされた公開データが本番サイトへ反映されます。

将来的な自動更新は、GitHub Actions の `workflow_dispatch` で手動実行できる workflow として設計します。`E_STAT_APP_ID` は GitHub Secrets から渡し、ログには出しません。実取得により公開データの値が変わるため、今回の変更では自動更新 workflow と PR 作成までは実装しません。

## 公開データの意味

`prices.annual.json` の価格は、都道府県全体平均ではなく都道府県代表地点価格です。ダッシュボード上の平均は 47 都道府県代表地点の単純平均であり、人口加重平均や全国統計値ではありません。`min_year=2002` により 2002 年以降を公開対象にしていますが、除外理由は現時点ではコード上から断定できません。

## フロントエンド

画面表示は `apps/rice-dashboard` の React/Vite フロントエンドで実装します。公開データの正本は引き続き `outputs/rice-dashboard/data` で、React アプリは `/data/*.json` を読み込みます。フロントエンドの ESLint、TypeScript 型チェック、単体テスト、ビルド、Playwright smoke test は `python3 scripts/check_quality.py` の標準チェックに含めます。AI エージェントがフロントエンドコードを作成・更新する場合は、提出前に ESLint と TypeScript 型チェックを実行し、警告を残さないでください。
