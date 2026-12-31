# AGENTS.md — AI エージェント開発規約・ガードレール

このドキュメントは、本リポジトリ（`t_TTS`）を変更・保守するすべての開発者および AI エージェントが遵守すべき設計原則・ディレクトリ構造・現行規約を定義します。

---

## 1. 絶対制約（Non-Negotiables）

1. **シークレット・個人パスのハードコード厳禁**
   - API キー、トークン、パスワード、個人情報、およびローカル PC 固有の絶対パス（`C:\Users\...` 等）をソースコード、設定ファイル、`AGENTS.md`、`docs/`、`README*` に絶対に含めないこと。
2. **ポータブル組み込み Python 前提の維持**
   - 本アプリは `setup.bat` で `bin/` 配下に構築される Windows Embeddable Python（Python 3.11 系 + `core/tkinter_files.zip`）で自己完結動作する設計である。システムグローバルな Python インストールや環境変数 `PATH`、レジストリへの依存を追加してはならない。
3. **非破壊・スコープ厳守**
   - 機能追加・バグ修正・リファクタリングを1回の変更に混在させないこと。
   - 公開リポジトリを汚染する内部エージェント用隠しフォルダ（`.agents/` 等）を作成しないこと。
4. **ドキュメント同期の徹底**
   - UI、機能、操作手順、設定項目（`sanitize_rules.json` 等）、依存関係などユーザー可視の変更を行った場合は、完了前に必ず `docs/SPEC.md` および3言語 README（`README.md`, `README.ja.md`, `README.zh-CN.md`）を同期更新すること。

---

## 2. 意図的に実装しない方針（Non-Goals）

- **MP4 動画出力機能の再実装は行わない**：過去の MP4 ハイライト動画出力機能は、より軽量で Markdown / Mermaid ネイティブ描画やクリックシークが可能な単一完結型 HTML プレイヤー出力（`core/html_generator.py`）へ置き換え済みのため、再実装しない。
- **システム Python への依存は持たせない**：ユーザー PC への Python 本体の事前インストールやシステム環境変数の変更を前提とする実装・手順は導入しない。

---

## 3. ディレクトリ・ファイル地図

```text
.
├── AGENTS.md                 # AI エージェント向け開発規約・構造地図（本書）
├── README.md                 # 英語 README（国際標準ルート）
├── README.ja.md              # 日本語 README
├── README.zh-CN.md           # 簡体字中国語 README
├── run.vbs                   # アプリ起動用 VBScript（bin\pythonw.exe でコンソール非表示起動）
├── setup.bat                 # 初回セットアップ（Embeddable Python + Tkinter + pip 依存導入）
├── sanitize_rules.json       # 音声読み上げ前の記号・URL・正規表現サニタイズ設定
├── bin/                      # [Git管理外] ポータブル Python 3.11 実行環境一式
├── core/                     # アプリケーション本体ソースコード
│   ├── main.pyw              # エントリポイント（DPI設定・画面左半分配置・Window初期化）
│   ├── ui.py                 # メイン GUI イベント制御とワーカースレッド管理（TTSUI）
│   ├── ui_widgets.py         # Tkinter / ttkbootstrap ウィジェット構築・レイアウト定義
│   ├── ui_helpers.py         # ファイル読込（UTF-8/CP932）・パラメータ自動計算・エンジン生成
│   ├── tts_engines.py        # TTS エンジン実装（EdgeTTSEngine / GTTSEngine / Pyttsx3Engine）
│   ├── sanitizer.py          # sanitize_rules.json の読込・自動生成とテキスト整形処理
│   ├── html_generator.py     # 単語タイムスタンプのアライメント・Base64音声埋込 HTML 出力
│   ├── html_template.py      # Notion 風インタラクティブ HTML プレイヤーの CSS/JS テンプレート
│   ├── logger.py             # スレッドセーフな UI エラーログ出力（UILogger）
│   ├── requirements.txt      # pip 依存パッケージ定義
│   └── tkinter_files.zip     # Embeddable Python 向け Tkinter / Tcl/Tk 補完アーカイブ
└── docs/                     # プロジェクト仕様・意思決定・検証手順
    ├── SPEC.md               # 現行コードに基づく事実ベースの機能仕様書
    ├── DECISIONS.md          # アーキテクチャ設計判断・Non-Goals・技術的負債バックログ
    ├── VERIFY.md             # デグレード防止用スモークテスト手順
    ├── demo/                 # README 用デモ録画の操作手順（demo.py）
    └── images/               # README に載せるデモ GIF
```

---

## 4. 現行コード規約（多数派パターンの凍結）

新規コードの追加・既存コードの改修時は、現行コードベースの多数派パターンに合わせて以下を遵守すること。

- **責務分離**：
  - ルート直下にはユーザー操作用ランチャー（`setup.bat`, `run.vbs`）・設定（`sanitize_rules.json`）・ドキュメントのみを配置し、Python モジュールはすべて `core/` 配下に配置する。
  - パス解決はカレントディレクトリに依存せず、`os.path.abspath(__file__)` を起点に算出する（`run.vbs` からの起動や `PyInstaller` 等の `sys.frozen` 双方を考慮した既存パターンを踏襲）。
- **命名規則**：
  - クラス名：`PascalCase`（例：`TTSUI`, `TextSanitizer`, `TTSEngineBase`, `EdgeTTSEngine`, `HtmlGenerator`, `UILogger`）
  - 関数・メソッド・変数名：`snake_case`
  - クラス内部専用のヘルパーメソッド：先頭アンダースコア `_`（例：`_create_smart_chunks`, `_log_internal`, `_get_html_template`）
- **型ヒントと Docstring**：
  - モジュール先頭で `typing`（`List`, `Dict`, `Any`, `Optional`, `Callable` 等）を用いた型アノテーションを付与し、クラス・主要メソッドには簡潔な Docstring を記述する。
- **スレッド・非同期・サブプロセス制御**：
  - GUI メインスレッドをブロックしないよう、音声合成やファイル変換は `threading.Thread(..., daemon=True)` のワーカースレッドで実行する（`EdgeTTSEngine` の非同期通信はワーカー内で `asyncio.run` を使用）。
  - ワーカースレッドから Tkinter ウィジェットを直接操作せず、必ず `root.after(0, ...)`（`UILogger` または `update_status_cb`）経由でメインスレッドに委譲する。
  - 外部バイナリ（`ffmpeg` 等）を `subprocess` で呼び出す際は、`creationflags=subprocess.CREATE_NO_WINDOW` を指定してコンソールウィンドウのちらつきを防止する。
- **UI トーン**：
  - デスクトップアプリ本体は `ttkbootstrap` の `"darkly"` テーマ（ダークモード）で統一し、日本語の番号付きステップラベルと丁寧なステータスメッセージを維持する。
  - 生成される HTML プレイヤーは可読性重視の Notion 風ライトモードデザインを維持する。

---

## 5. 現行コードの外れ値・注意事項メモ（改修時の留意点）

以下は現行コード内に存在する不統一・既知の留意点であり、通常の機能追加時に無断で一括変更せず、専用のリファクタリング／バグ修正タスクとして扱うこと（詳細は `docs/DECISIONS.md` のバックログ参照）。

- `core/ui.py` の一部イベントハンドラと `core/main.pyw` は簡潔さ優先で最小限の型ヒント構成となっている。
- `core/sanitizer.py` では `sanitize_rules.json` の正規表現リストに加えて、`sanitize()` 内でも Mermaid コードブロック除去が明示的に実行されている（JSON ルール編集時の誤読み上げ防止の安全策）。
- `core/ui_widgets.py` の UI セクション見出し番号は `1.`〜`5.` の次が開始ボタン（コード内コメント `# 6. Start Button`）を挟んで `7. エラーログ` となっている。
- `core/html_template.py` は単一完結型 HTML プレイヤーの CSS / JavaScript テンプレート全体を保持する性質上 300行を超えているが、ロジック（`core/html_generator.py`）とは分離済みである。
