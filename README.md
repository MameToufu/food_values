# 米価格ダッシュボード

e-Stat の小売物価統計調査から米関連品目の年平均価格を取得し、都道府県代表地点の価格推移と明細を確認できる静的ダッシュボードです。

公開アプリは React/Vite でビルドし、`outputs/rice-dashboard` 配下の静的ファイルとして配信します。データ取得時に使う e-Stat API キーは公開ファイルへ含めません。

## 特長

- e-Stat の統計表 `0003420453` から米関連品目の年平均価格を整形
- 「コシヒカリ」と「コシヒカリ以外」の品目を表示対象として収録
- 都道府県代表地点の推移、年次明細、公開用 JSON を静的ファイルとして配信
- Cloudflare Pages、GitHub Pages などの静的ホスティングで運用可能
- Python の取得・整形パイプラインと、ブラウザだけで動くフロントエンドを分離

## デモ

公開デモ URL は未設定です。React 開発サーバーで確認する場合は次のコマンドを使います。

```bash
cd apps/rice-dashboard
npm ci
npm run dev
```

ブラウザで `http://localhost:3000` を開いてください。

ビルド済みの静的ファイルを確認する場合は、先にビルドしてから配信します。

```bash
cd apps/rice-dashboard
npm run build
cd ../..
python3 -m http.server 8787 --directory outputs/rice-dashboard
```

ブラウザで `http://localhost:8787` を開いてください。

## リポジトリ構成

```text
outputs/rice-dashboard/      公開対象の静的ダッシュボード
outputs/rice-dashboard/data/ 公開用に整形済みの JSON データ
apps/rice-dashboard/         React/Vite フロントエンドソース
work/rice_price_api/         e-Stat 取得・整形パイプライン
scripts/                     品質チェック、Git hooks、シークレット検査
docs/                        ローカル管理の設計メモ、レビュー資料
```

## 必要なもの

- Python 3.12 以上
- e-Stat API のアプリケーション ID

静的ダッシュボードを閲覧するだけなら e-Stat API のアプリケーション ID は不要です。データを更新する場合だけ必要です。

## セットアップ

リポジトリを取得します。

```bash
git clone <repository-url>
cd food_values
```

必要に応じて Git hooks を有効化します。

```bash
python3 scripts/install_hooks.py
```

データ更新を行う場合は `.env.example` を `.env` にコピーし、`E_STAT_APP_ID` を設定してください。

```bash
cp .env.example .env
```

`.env` は Git 管理対象外です。実際のアプリケーション ID をコミットしないでください。

## データ更新

次のコマンドで e-Stat からデータを取得し、公開用 JSON を生成します。

```bash
python3 work/rice_price_api/fetch_estat.py
```

生成物は `outputs/rice-dashboard/data` に出力されます。取得元や収録範囲などのメタデータは `outputs/rice-dashboard/data/manifest.json` に含まれます。

`E_STAT_APP_ID` が環境にない場合、e-Stat API からの実取得は実行できません。ローカル確認では既存の公開 JSON、fixture、単体テスト、schema 検証を使ってください。取得スクリプトは payload 検証に失敗した場合、公開ディレクトリを更新せず、raw データ側の `validation_errors.json` に理由を出力します。

## 公開データの注意点

公開 JSON の価格は、都道府県全体の平均ではなく、年ごとの都道府県代表地点の小売価格です。ダッシュボード上の平均値は、47 都道府県代表地点の単純平均として扱うべきで、人口加重平均や e-Stat 上の全国統計値ではありません。

公開 JSON は次のファイルで構成します。

- `manifest.json`: schema version、取得日時、生成日時、統計表 ID、年範囲、件数、関連ファイル一覧
- `items.json`: 対象品目、品目名、検証状況、主要確認対象、ダッシュボード表示対象
- `prefectures.json`: 都道府県コード、都道府県名、県庁所在地、現在の代表地点コード
- `representative_areas.json`: 年ごとの代表地点履歴
- `prices.annual.json`: 年平均価格の明細。品目、地域、都道府県、年、価格、単位、代表地点判定を保持

欠損価格は `price_yen: null` で表し、単位は各価格行の `unit` に保持します。`min_year=2002` により、公開ダッシュボードの表示対象は 2002 年以降です。現時点では除外理由はコード上で明文化されていないため、仕様上の事実として扱います。

公開 JSON には e-Stat API キーを含めません。データを再利用する場合は、コードライセンスとは別に e-Stat 由来データの利用条件を確認してください。

`apps/rice-dashboard` は v2.0 フロントエンドの正式なソースです。`docs/` 配下はローカル管理の設計資料置き場として扱います。公開が必要な説明は、この README と各サブディレクトリの README に集約します。

## 静的ホスティングへのデプロイ

React フロントエンドをビルドし、`outputs/rice-dashboard` を公開ディレクトリとして指定してください。

Cloudflare Pages の設定例:

- Production branch: `main`
- Build command: `cd apps/rice-dashboard && npm ci && npm run build`
- Build output directory: `outputs/rice-dashboard`
- Root directory: repository root

## 開発

標準の品質チェックは次のコマンドに集約しています。

```bash
python3 scripts/check_quality.py
```

このチェックには Ruff、Pyright、シークレット検査、Python 単体テスト、React フロントエンドの依存インストール、ESLint、TypeScript 型チェック、単体テスト、ビルド、Playwright smoke test が含まれます。ESLint は警告も失敗として扱うため、React/Vite/TypeScript のコードは警告 0 件まで修正してください。Ruff と Pyright は `scripts/check_quality.py` 内でバージョンを固定しています。Ruff の自動修正と format を実行する場合は次のコマンドを使います。

```bash
python3 scripts/check_quality.py --fix
```

pre-commit と同じ軽量チェックだけを実行する場合は、次を使います。このチェックには React フロントエンドの ESLint 警告ゼロ確認と TypeScript 型チェックも含まれます。

```bash
python3 scripts/check_quality.py --fast
```

通常の変更は作業ブランチで行い、`python3 scripts/check_quality.py` が成功した状態で Pull Request を作成してください。AI エージェントが React/Vite/TypeScript のコードを作成・更新する場合も、提出前に `npm --prefix apps/rice-dashboard run lint` と `npm --prefix apps/rice-dashboard run typecheck`、またはルートの品質チェックを実行し、警告を残さないでください。

## データソース

このプロジェクトは e-Stat の小売物価統計調査をもとに、公開ダッシュボード向けの派生データを生成します。

- 統計表 ID: `0003420453`
- 対象品目: `01001`, `01002`
- 公開データ: `outputs/rice-dashboard/data/*.json`

データを再利用する場合は、生成済み JSON の `manifest.json` と e-Stat 側の利用条件を確認してください。

## 貢献

Issue や Pull Request を歓迎します。変更を送る前に、少なくとも次を確認してください。

1. `python3 scripts/check_quality.py` が成功している
2. API キーやローカルの `.env` を含めていない
3. 公開用データを変更した場合は、取得元や生成日時が `manifest.json` に反映されている

## ライセンス

このプロジェクトのコードはパブリックドメイン相当の The Unlicense で公開します。詳細は [LICENSE](LICENSE) を参照してください。
