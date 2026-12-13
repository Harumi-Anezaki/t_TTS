import tkinter as tk
from tkinter import filedialog
import ttkbootstrap as ttk
from ttkbootstrap.dialogs import Messagebox
from pathlib import Path
import threading
import traceback
import webbrowser
from typing import Optional

from core.logger import UILogger
from core.sanitizer import TextSanitizer
from core.ui_helpers import (
    build_save_dialog_options,
    calculate_auto_parameters,
    create_tts_engine,
    read_text_file_with_fallback,
)
from core.ui_widgets import build_main_widgets

class TTSUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        
        self.auto_adjust_enabled = True
        self._after_id = None
        self.file_text = None
        
        self.create_widgets()
        
        self.logger = UILogger(self.error_area, self.root)
        self.sanitizer = TextSanitizer(self.logger)
        self.sanitizer.load_rules()

    def create_widgets(self) -> None:
        """Delegates widget layout construction to core.ui_widgets.build_main_widgets."""
        build_main_widgets(self)

    def load_from_file(self):
        filepath = filedialog.askopenfilename(
            parent=self.root,
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            title="読み込むテキストファイルを選択してください"
        )
        if not filepath:
            return

        try:
            self.file_text = read_text_file_with_fallback(filepath)
            self.text_area.config(state="normal")
            self.text_area.delete("1.0", tk.END)
            self.text_area.insert(tk.END, f"【ファイル選択中】\n{filepath}\n\n※ファイルから直接読み込んで変換します。\n※動作を軽くするため、テキストのプレビューは省略されています。")
            self.text_area.config(state="disabled")

            self.clear_file_btn.config(state="normal")

            text_length = len(self.file_text)
            self.char_count_label.config(text=f"現在の文字数: {text_length:,} 文字 (ファイル)")
            
            if self.auto_adjust_enabled and text_length > 0:
                self.calculate_and_set_parameters(text_length)
            
            self.status_label.config(text="ファイルを選択しました。保存ボタンを押して変換を開始してください。", bootstyle="info")

        except Exception as e:
            self.logger.log("ファイル読み込みエラー", str(e))

    def clear_file_selection(self):
        self.file_text = None
        self.text_area.config(state="normal")
        self.text_area.delete("1.0", tk.END)
        self.clear_file_btn.config(state="disabled")
        self.status_label.config(text="待機中...", bootstyle="default")
        self._update_text_info()

    def toggle_params_state(self):
        engine = self.engine_var.get()
        state = "disabled" if engine == "pyttsx3" else "normal"
        
        self.chunk_entry.config(state=state)
        self.wait_min_entry.config(state=state)
        self.wait_max_entry.config(state=state)
        
        if engine == "pyttsx3":
            self.reset_btn.config(state="disabled")
        elif not self.auto_adjust_enabled:
            self.reset_btn.config(state="normal")

    def on_text_modified(self, event):
        if self.file_text is not None:
            self.text_area.edit_modified(False)
            return

        if self.text_area.edit_modified():
            if self._after_id is not None:
                self.root.after_cancel(self._after_id)
            
            self._after_id = self.root.after(500, self._update_text_info)
            self.text_area.edit_modified(False)

    def _update_text_info(self):
        if self.file_text is not None:
            text_length = len(self.file_text)
        else:
            text_length = len(self.text_area.get("1.0", "end-1c").strip())
            
        self.char_count_label.config(text=f"現在の文字数: {text_length:,} 文字")
        
        if self.auto_adjust_enabled and text_length > 0:
            self.calculate_and_set_parameters(text_length)

    def calculate_and_set_parameters(self, length: int) -> None:
        chunk, w_min, w_max = calculate_auto_parameters(
            length,
            self.chunk_var.get(),
            self.engine_var.get(),
        )
        self.chunk_var.set(str(chunk))
        self.wait_min_var.set(f"{w_min:.1f}")
        self.wait_max_var.set(f"{w_max:.1f}")

    def disable_auto_adjust(self, event):
        if self.auto_adjust_enabled and self.engine_var.get() != "pyttsx3":
            self.auto_adjust_enabled = False
            self.reset_btn.config(state="normal")
            self.char_count_label.config(bootstyle="danger", text=self.char_count_label.cget("text").replace(" (手動設定中)", "") + " (手動設定中)")

    def enable_auto_adjust(self):
        self.auto_adjust_enabled = True
        self.reset_btn.config(state="disabled")
        self._update_text_info()

    def update_status_cb(self, message: str, progress: float) -> None:
        """Callback to update status and progress bar from worker threads."""
        self.root.after(0, self._update_status_internal, message, progress)

    def _update_status_internal(self, message: str, progress: float) -> None:
        self.status_label.config(text=message, bootstyle="default")
        self.progress["value"] = progress

    def start_processing(self):
        self.sanitizer.load_rules()
        
        if self.file_text is not None:
            original_text = self.file_text.strip()
        else:
            original_text = self.text_area.get("1.0", "end-1c").strip()
            
        sanitized_text = self.sanitizer.sanitize(original_text)
            
        if not sanitized_text:
            Messagebox.show_warning("テキストを入力するか、ファイルを選択してください。", title="警告", parent=self.root)
            return

        engine_choice = self.engine_var.get()
        lang_choice = self.lang_var.get()
        gender_choice = self.gender_var.get()
        output_format = self.output_format_var.get()
        speed = float(self.speed_var.get())
        chunk_size = w_min = w_max = 0

        if output_format == "HTML" and engine_choice != "edge-tts":
            Messagebox.show_warning("HTML出力は Edge-TTS エンジンを選択している時のみ利用可能です。", title="警告", parent=self.root)
            return

        if engine_choice in ["gTTS", "edge-tts"]:
            try:
                chunk_size = int(self.chunk_var.get())
                w_min = float(self.wait_min_var.get())
                w_max = float(self.wait_max_var.get())
            except ValueError:
                self.logger.log("パラメータエラー", "待機時間やチャンク数には数値を入力してください。")
                return

        default_ext, current_time_str, file_types = build_save_dialog_options(
            engine_choice,
            output_format,
        )

        save_path = filedialog.asksaveasfilename(
            parent=self.root,
            defaultextension=default_ext,
            initialfile=current_time_str,
            filetypes=file_types,
            title="保存先を選んでください"
        )
        
        if not save_path:
            return

        # Disable UI elements
        self.start_btn.config(state="disabled")
        self.load_btn.config(state="disabled")
        self.clear_file_btn.config(state="disabled")
        self.text_area.config(state="disabled")
        self.progress["value"] = 0
        self.logger.clear()

        self.status_label.config(text="[1/5] バックグラウンドスレッドを起動中...", bootstyle="default")
        self.root.update_idletasks()
        
        thread = threading.Thread(
            target=self.process_thread_wrapper, 
            args=(original_text, sanitized_text, engine_choice, chunk_size, w_min, w_max, lang_choice, gender_choice, save_path, output_format, speed)
        )
        thread.daemon = True
        thread.start()

    def process_thread_wrapper(self, original_text, sanitized_text, engine_choice, chunk_size, w_min, w_max, lang_choice, gender_choice, save_path, output_format, speed):
        """Wrapper to instantiate engine and catch global errors."""
        try:
            engine = create_tts_engine(engine_choice, self.update_status_cb)
            engine.process(original_text, sanitized_text, chunk_size, w_min, w_max, lang_choice, gender_choice, save_path, output_format=output_format, speed=speed)
            
            self.root.after(0, self.finish_processing, True, f"保存完了: {save_path}", None, save_path)
        except Exception as e:
            error_details = traceback.format_exc()
            self.root.after(0, self.finish_processing, False, str(e), error_details, None)

    def finish_processing(
        self,
        success: bool,
        message: str,
        error_details: Optional[str],
        save_path: Optional[str] = None,
    ) -> None:
        self.start_btn.config(state="normal")
        self.load_btn.config(state="normal")
        
        if self.file_text is None:
            self.text_area.config(state="normal")
        else:
            self.clear_file_btn.config(state="normal")
        
        if success:
            self.status_label.config(text="完了", bootstyle="info")
            self.progress["value"] = 100
            self.logger.clear()
            if save_path and save_path.endswith(".html"):
                webbrowser.open(Path(save_path).resolve().as_uri())
            Messagebox.show_info(message, title="完了", parent=self.root)
        else:
            current_status = self.status_label.cget("text")
            self.status_label.config(text=f"処理停止 (エラー発生): {current_status}", bootstyle="danger")
            self.logger.log(message, error_details)
