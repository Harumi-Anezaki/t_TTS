import base64
import os
from typing import Any, Dict, List

from core.html_template import build_html_template


class HtmlGenerator:
    """
    Generates an interactive HTML file with synchronized audio and highlighted text.
    The output HTML embeds Base64 audio and uses Marked.js / Mermaid.js for rendering.
    """

    def __init__(
        self,
        text: str,
        word_boundaries: List[Dict[str, Any]],
        audio_path: str,
        output_path: str,
        speed: float = 1.0,
    ) -> None:
        """
        Initializes the HtmlGenerator.

        Args:
            text (str): The original markdown text.
            word_boundaries (List[Dict[str, Any]]): List of word boundary dictionaries containing offset, duration, and text.
            audio_path (str): Path to the temporary combined audio file.
            output_path (str): Path where the final HTML file will be saved.
            speed (float): The playback speed to be set initially in the HTML player.
        """
        self.text = text
        self.word_boundaries = word_boundaries
        self.audio_path = audio_path
        self.output_path = os.path.abspath(output_path)
        self.speed = speed

    def generate(self) -> None:
        """
        Processes the text and word boundaries to generate the interactive HTML file.
        Aligns TTS timestamps with the original markdown text and injects highlights.
        """
        # 1. 単語のアライメント（テキスト内の位置を特定）
        aligned = []
        search_start = 0
        for wb in self.word_boundaries:
            word = wb['text']
            idx = self.text.find(word, search_start)

            if idx != -1:
                jump = idx - search_start
                is_safe_jump = True

                # 安全なジャンプ（本来のテキストストリーム上でのマッチ）であるかを検証
                # TTSの読み上げによる単語の変化（「1」→「いち」等）で、
                # 全く関係ない後ろのテキストに誤爆してジャンプしてしまうのを防ぐ
                if jump > 15:
                    if jump > 1000 and len(word) <= 4:
                        is_safe_jump = False
                    elif jump > 200 and len(word) <= 3:
                        is_safe_jump = False
                    elif jump > 50 and len(word) <= 2:
                        is_safe_jump = False
                    elif jump > 15 and len(word) <= 1:
                        is_safe_jump = False

                if not is_safe_jump:
                    idx = -1

            if idx != -1:
                aligned.append((idx, idx + len(word), wb))
                search_start = idx + len(word)

        # 2. HTMLの<span>タグの代わりに、一意のプレースホルダーをMarkdownに埋め込む
        # （バッククォート内などでHTMLエスケープされるのを防ぐため）
        marked_text = self.text
        span_data: Dict[int, Dict[str, float]] = {}
        # 後ろから置換することでインデックスのズレを防ぐ
        for i, (start, end, wb) in reversed(list(enumerate(aligned))):
            word = marked_text[start:end]
            start_sec = wb['offset'] / 10_000_000.0
            end_sec = (wb['offset'] + wb['duration']) / 10_000_000.0

            span_data[i] = {
                "start": start_sec,
                "end": end_sec,
            }
            placeholder_start = f"@@@HL_START_{i}@@@"
            placeholder_end = f"@@@HL_END_{i}@@@"
            marked_text = marked_text[:start] + placeholder_start + word + placeholder_end + marked_text[end:]

        # 3. 音声ファイルをBase64エンコードして完全ポータブルにする
        with open(self.audio_path, "rb") as f:
            audio_b64 = base64.b64encode(f.read()).decode("utf-8")

        # 4. HTMLの生成
        html_content = self._get_html_template(marked_text, audio_b64, span_data)

        with open(self.output_path, "w", encoding="utf-8") as f:
            f.write(html_content)

    def _get_html_template(
        self,
        markdown_text: str,
        audio_b64: str,
        span_data: Dict[int, Dict[str, float]],
    ) -> str:
        """Delegates HTML construction to core.html_template.build_html_template."""
        return build_html_template(markdown_text, audio_b64, span_data, self.speed)
