from datetime import datetime
from typing import Callable, List, Tuple

from core.tts_engines import EdgeTTSEngine, GTTSEngine, Pyttsx3Engine, TTSEngineBase


def read_text_file_with_fallback(filepath: str) -> str:
    """
    Reads a text file using UTF-8 encoding, falling back to CP932 (Shift_JIS) on decode error.
    """
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return f.read()
    except UnicodeDecodeError:
        with open(filepath, "r", encoding="cp932") as f:
            return f.read()


def calculate_auto_parameters(length: int, chunk_val: str, engine: str) -> Tuple[int, float, float]:
    """
    Calculates chunk size and min/max wait intervals based on text length and selected TTS engine.
    """
    chunk = int(chunk_val) if chunk_val.isdigit() else 1000

    if engine == "gTTS":
        w_min, w_max = 3.0, 5.0
        if length >= 20000:
            extra_steps = (length - 10000) // 10000
            w_min += extra_steps * 0.5
            w_max += extra_steps * 0.5
    else:
        w_min, w_max = 1.0, 2.0
        if length >= 50000:
            w_min, w_max = 1.5, 3.0

    return chunk, w_min, w_max


def build_save_dialog_options(
    engine_choice: str,
    output_format: str,
) -> Tuple[str, str, List[Tuple[str, str]]]:
    """
    Returns (default_ext, initial_filename, file_types) for the Save As dialog.
    """
    if output_format == "HTML":
        default_ext = ".html"
        file_types = [("HTML Files", "*.html"), ("All Files", "*.*")]
    else:
        default_ext = ".mp3" if engine_choice in ["gTTS", "edge-tts"] else ".wav"
        file_types = [("Audio Files", "*.mp3 *.wav"), ("All Files", "*.*")]

    initial_filename = datetime.now().strftime("%Y%m%d_%H%M_output") + default_ext
    return default_ext, initial_filename, file_types


def create_tts_engine(
    engine_choice: str,
    update_status_cb: Callable[[str, float], None],
) -> TTSEngineBase:
    """
    Instantiates the selected TTS engine implementation.
    """
    if engine_choice == "edge-tts":
        return EdgeTTSEngine(update_status_cb)
    if engine_choice == "gTTS":
        return GTTSEngine(update_status_cb)
    return Pyttsx3Engine(update_status_cb)
