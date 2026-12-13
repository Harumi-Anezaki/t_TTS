import tkinter as tk
from typing import Any
import ttkbootstrap as ttk


def build_main_widgets(ui: Any) -> None:
    """
    Constructs and lays out all Tkinter / ttkbootstrap widgets on the TTSUI instance.
    """
    # 1. Engine Selection
    engine_frame = ttk.Labelframe(ui.root, text="1. 音声合成エンジンの選択", padding=10)
    engine_frame.pack(fill="x", pady=(0, 10))

    ui.engine_var = ttk.StringVar(value="edge-tts")

    ttk.Radiobutton(
        engine_frame,
        text="Edge-TTS (★推奨 / 超高音質・制限ほぼなし・男女選択可)",
        variable=ui.engine_var,
        value="edge-tts",
        bootstyle="info",
        command=ui.toggle_params_state,
    ).pack(anchor="w", pady=4)
    ttk.Radiobutton(
        engine_frame,
        text="gTTS (Google翻訳の裏技 / 制限厳しめ・長文非推奨)",
        variable=ui.engine_var,
        value="gTTS",
        command=ui.toggle_params_state,
    ).pack(anchor="w", pady=4)
    ttk.Radiobutton(
        engine_frame,
        text="pyttsx3 (PC内蔵の旧音声 / 通信不要・一括処理のみ)",
        variable=ui.engine_var,
        value="pyttsx3",
        command=ui.toggle_params_state,
    ).pack(anchor="w", pady=4)

    # 2. Language and Gender
    lang_frame = ttk.Labelframe(ui.root, text="2. 言語と声質(性別)の選択", padding=10)
    lang_frame.pack(fill="x", pady=(0, 10))

    ui.lang_var = ttk.StringVar(value="ja")
    ui.gender_var = ttk.StringVar(value="Male")

    ttk.Label(lang_frame, text="【言語】", font=("Helvetica", 10, "bold")).grid(row=0, column=0, pady=5, sticky="e")
    ttk.Radiobutton(lang_frame, text="日本語", variable=ui.lang_var, value="ja", bootstyle="primary").grid(row=0, column=1, padx=10)
    ttk.Radiobutton(lang_frame, text="英語", variable=ui.lang_var, value="en", bootstyle="primary").grid(row=0, column=2, padx=10)

    ttk.Label(lang_frame, text="【声質 (Edge専用)】", font=("Helvetica", 10, "bold")).grid(row=1, column=0, pady=5, sticky="e")
    ttk.Radiobutton(lang_frame, text="男性 (Keita / Guy)", variable=ui.gender_var, value="Male", bootstyle="primary").grid(row=1, column=1, padx=10)
    ttk.Radiobutton(lang_frame, text="女性 (Nanami / Aria)", variable=ui.gender_var, value="Female", bootstyle="primary").grid(row=1, column=2, padx=10)

    # 3. Output Format
    format_frame = ttk.Labelframe(ui.root, text="3. 出力形式の選択", padding=10)
    format_frame.pack(fill="x", pady=(0, 10))
    ui.output_format_var = ttk.StringVar(value="HTML")
    ttk.Radiobutton(format_frame, text="音声のみ (MP3/WAV)", variable=ui.output_format_var, value="MP3", bootstyle="primary").pack(side="left", padx=10)
    ttk.Radiobutton(format_frame, text="ブラウザ再生用・ハイライト付き (HTML) ※Edge専用", variable=ui.output_format_var, value="HTML", bootstyle="primary").pack(side="left", padx=10)

    # 4. Text Input / File Load
    input_header_frame = ttk.Frame(ui.root)
    input_header_frame.pack(fill="x", pady=(10, 0))

    ttk.Label(input_header_frame, text="4. 読み上げたいテキスト (直接入力 or ファイル選択):", font=("Helvetica", 11, "bold")).pack(side="left")

    ui.load_btn = ttk.Button(input_header_frame, text="📁 ファイルを選択", bootstyle="outline-primary", command=ui.load_from_file)
    ui.load_btn.pack(side="right", padx=5)

    ui.clear_file_btn = ttk.Button(input_header_frame, text="✖ 選択解除", bootstyle="outline-danger", command=ui.clear_file_selection, state="disabled")
    ui.clear_file_btn.pack(side="right", padx=5)

    text_frame = ttk.Frame(ui.root)
    text_frame.pack(fill="both", expand=True, pady=(5, 10))

    scrollbar = ttk.Scrollbar(text_frame, bootstyle="round")
    scrollbar.pack(side="right", fill="y")

    ui.text_area = tk.Text(
        text_frame,
        height=8,
        font=("Helvetica", 11),
        yscrollcommand=scrollbar.set,
        bg="#2b2b2b",
        fg="#ffffff",
        insertbackground="white",
    )
    ui.text_area.pack(side="left", fill="both", expand=True)
    scrollbar.config(command=ui.text_area.yview)
    ui.text_area.bind("<<Modified>>", ui.on_text_modified)

    ui.char_count_label = ttk.Label(ui.root, text="現在の文字数: 0文字", font=("Helvetica", 10, "bold"), bootstyle="info")
    ui.char_count_label.pack(anchor="e")

    # 5. Parameters
    ui.param_frame = ttk.Labelframe(ui.root, text="5. 変換パラメータ（自動調整 / 手動変更可）", padding=10)
    ui.param_frame.pack(fill="x", pady=10)

    ttk.Label(ui.param_frame, text="処理文字数 (チャンク):").grid(row=0, column=0, sticky="e", pady=5)
    ui.chunk_var = ttk.StringVar(value="1000")
    ui.chunk_entry = ttk.Entry(ui.param_frame, textvariable=ui.chunk_var, width=10)
    ui.chunk_entry.grid(row=0, column=1, sticky="w", padx=5)

    ttk.Label(ui.param_frame, text="待機時間 (最小) 秒:").grid(row=0, column=2, sticky="e", pady=5)
    ui.wait_min_var = ttk.StringVar(value="1.0")
    ui.wait_min_entry = ttk.Entry(ui.param_frame, textvariable=ui.wait_min_var, width=10)
    ui.wait_min_entry.grid(row=0, column=3, sticky="w", padx=5)

    ttk.Label(ui.param_frame, text="待機時間 (最大) 秒:").grid(row=1, column=2, sticky="e", pady=5)
    ui.wait_max_var = ttk.StringVar(value="2.0")
    ui.wait_max_entry = ttk.Entry(ui.param_frame, textvariable=ui.wait_max_var, width=10)
    ui.wait_max_entry.grid(row=1, column=3, sticky="w", padx=5)

    ttk.Label(ui.param_frame, text="再生速度 (倍速):").grid(row=2, column=0, sticky="e", pady=5)
    ui.speed_var = ttk.StringVar(value="2.5")
    ui.speed_entry = ttk.Combobox(
        ui.param_frame,
        textvariable=ui.speed_var,
        values=["1.0", "1.5", "2.0", "2.5", "3.0"],
        state="readonly",
        width=8,
    )
    ui.speed_entry.grid(row=2, column=1, sticky="w", padx=5)

    for entry in (ui.chunk_entry, ui.wait_min_entry, ui.wait_max_entry):
        entry.bind("<KeyRelease>", ui.disable_auto_adjust)

    ui.reset_btn = ttk.Button(ui.param_frame, text="自動調整に戻す", bootstyle="warning-outline", command=ui.enable_auto_adjust, state="disabled")
    ui.reset_btn.grid(row=1, column=0, columnspan=2, pady=5)

    # Progress and Status
    ui.status_label = ttk.Label(ui.root, text="待機中...", font=("Helvetica", 11, "bold"))
    ui.status_label.pack(pady=(5, 5))
    ui.progress = ttk.Progressbar(ui.root, orient="horizontal", length=100, mode="determinate", bootstyle="success-striped")
    ui.progress.pack(fill="x", pady=5)

    # 6. Start Button
    ui.start_btn = ttk.Button(ui.root, text="処理を開始して保存", bootstyle="success", command=ui.start_processing)
    ui.start_btn.pack(pady=15, fill="x")

    # 7. Error Log Area
    ui.error_frame = ttk.Labelframe(ui.root, text="7. エラーログ (問題発生時のみ出力されます)", padding=5, bootstyle="danger")
    ui.error_frame.pack(fill="both", expand=True, pady=(0, 10))

    error_scroll = ttk.Scrollbar(ui.error_frame)
    error_scroll.pack(side="right", fill="y")

    ui.error_area = tk.Text(
        ui.error_frame,
        height=4,
        font=("Consolas", 9),
        yscrollcommand=error_scroll.set,
        bg="#3b1c1c",
        fg="#ff9999",
        insertbackground="white",
    )
    ui.error_area.pack(side="left", fill="both", expand=True)
    error_scroll.config(command=ui.error_area.yview)

    ui.error_area.insert(tk.END, "※エラーは発生していません。")
    ui.error_area.config(state="disabled")
