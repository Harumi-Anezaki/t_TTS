# 設計判断・非目標・技術的負債記録（DECISIONS.md）

本ドキュメントは、`t_TTS` における主要なアーキテクチャ上の意思決定、意図的に実装しない機能（Non-Goals）、および今後の改善・修正バックログを記録します。

---

## 1. 確定済みの設計判断（Architectural Decisions）

### ADR-01: ポータブル組み込み Python（Embeddable Package）＋ VBScript 起動の採用
- **背景**：エンドユーザーの Windows PC に Python 本体のインストールや環境変数 `PATH` 設定を要求すると導入障壁が高く、環境差異によるトラブルも発生しやすい。また `.bat` 直接起動では黒いコンソール画面が背後に残り続ける。
- **決定**：`setup.bat` で `bin/` 配下に Python 3.11 Embeddable Package と `core/tkinter_files.zip` を展開してローカル完結環境を構築し、日常起動は `run.vbs` から `bin\pythonw.exe core\main.pyw` をウィンドウ非表示（スタイル `0`）で呼び出す方式とする。アンインストールはフォルダ削除のみで完結させる。

### ADR-02: MP4 ハイライト動画出力から単一完結型 HTML プレイヤーへの移行
- **背景**：動画エンコードによる出力は生成時間が長く、見出し・表・コールアウト・Mermaid 図を含む複雑な Markdown レイアウトの再現や、読みたい箇所からのクリック再生・再生中の自由な倍速変更が困難だった。
- **決定**：ハイライト付き出力は Base64 音声を内包した単一 `.html` ファイル生成（`core/html_generator.py`）に一本化し、ブラウザ上での Markdown / Mermaid ネイティブ描画・蛍光イエロー同期ハイライト・自動スクロール・単語クリックシークを提供する。

### ADR-03: サニタイズ処理と HTML 表示用元テキストの分離
- **背景**：記号・URL・Mermaid 記法・括弧などをそのまま TTS に渡すと不自然な読み上げになる一方、サニタイズ後のテキストを HTML 表示に使うと Markdown 構造や図表が破壊される。
- **決定**：TTS 音声生成には `TextSanitizer` 通過後の `sanitized_text` を使用し、`HtmlGenerator` にはサニタイズ前の `original_text` を渡したうえで、`WordBoundary` の単語位置を距離制限付き前方探索で元テキストへアライメントする方式を採用する。

### ADR-04: アクセス制限緩和のためのスマートチャンク分割とランダム待機
- **背景**：長文テキストを `edge-tts` や `gTTS` へ一度に送信するとタイムアウトやレート制限エラーが発生しやすい。
- **決定**：句点・改行を基準に文を壊さずチャンク分割（初期値 1000 文字）し、チャンク間にランダム待機時間（文字数と選択エンジンに応じて自動調整、手動変更も可）を挟んで順次結合する。

---

## 2. 意図的に実装しない機能（Non-Goals）

- **MP4 動画出力機能の再実装**：HTML プレイヤーへ置き換えたため再実装しない。
- **システム Python への依存**：PC 本体への Python インストールやシステム環境変数・レジストリ変更を前提とする機能・構成は持たせない。

### 追加確認待ち（必要に応じてユーザー追記）
- 生成 HTML の完全オフライン表示対応（現在は音声は Base64 内包でオフライン対応済み、Markdown / Mermaid 描画用の `marked.min.js` と `mermaid.min.js` のみ CDN 読み込み）の要否。

---

## 3. 技術的負債・潜在バグ解消履歴（Phase 4 完了記録）

ガバナンス移行後の Phase 4（掃除・ファイル分割およびバックログ修正）にて、以下の項目を解消済みです。

1. **[解消済み] `core/ui.py` 完了処理時の `save_path` スコープ修正**
   - `process_thread_wrapper` から `finish_processing` へ `save_path` を引き渡し、`Path(save_path).resolve().as_uri()` で生成 HTML を安全に既定ブラウザで開くよう修正。
2. **[解消済み] `GTTSEngine` における再生速度（倍速）保存対応**
   - `TTSEngineBase._save_mp3_with_speed` に `imageio-ffmpeg`（`atempo`）による倍速 MP3 書き出し処理を共通化し、`EdgeTTSEngine` と `GTTSEngine` の双方で UI 指定の倍速（`1.0x`〜`3.0x`）が反映されるよう統一。
3. **[解消済み] `sanitize_rules.json` と `core/sanitizer.py` デフォルト定義の同期**
   - `TextSanitizer._get_default_rules()` に Mermaid ブロックおよび記号削除ルールを反映し、設定ファイル再生成時の乖離を解消。
4. **[解消済み] 未使用 import・作業メモコメント・旧キャッシュ残骸の掃除**
   - `core/tts_engines.py` の未使用 `import traceback` 削除、ローカル `import` のモジュール先頭への整理、`core/ui.py` の `# FIX:` コメント除去、および旧 `.pyc` キャッシュの削除を実施。
5. **[解消済み] 300行超モジュールの責務分割**
   - `core/html_generator.py`（旧444行）をアライメント・出力制御（約104行）と HTML/CSS/JS テンプレート定義 `core/html_template.py` へ分離。
   - `core/ui.py`（旧377行）をイベント・スレッド制御（約245行）、ウィジェット構築 `core/ui_widgets.py`（約161行）、純粋ヘルパー関数 `core/ui_helpers.py`（約68行）へ分離。
