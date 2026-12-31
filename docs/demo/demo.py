"""README のデモ GIF を録画する時の操作手順（AI エージェントの録画スキルが読む）"""
import time

APP = "core/main.pyw"
SIZE = (820, 940)
ALT = {
    "README.md": "Demo: choose a voice, type text, set the speed and save it as a highlighted HTML player",
    "README.ja.md": "デモ：声を選び、文章を入力して倍速を決め、ハイライト付き HTML として保存する",
    "README.zh-CN.md": "演示：选择声音、输入文字、设置倍速，并保存为带高亮的 HTML 播放器",
}


class SampleEngine:
    """音声合成のサービスにつながず、進み方だけを見せる"""

    def __init__(self, update):
        self.update = update

    def process(self, *args, **options):
        for step in range(1, 6):
            self.update(f"[{step}/5] 音声を合成しています...", step * 20)
            time.sleep(0.3)


def before_load(demo):
    from core import ui_helpers
    ui_helpers.create_tts_engine = lambda choice, update: SampleEngine(update)


def run(demo):
    demo.click("女性 (Nanami / Aria)", after=0.3)
    demo.type(demo.widget(kind="Text", index=0), "こんにちは。今日はいい天気です。", after=0.8)
    demo.select(demo.widget(kind="Combobox"), "1.5")
    demo.file("sample.html")
    demo.click("処理を開始して保存")
    demo.wait_until("OK")
    demo.wait(0.8)
    demo.click("OK")
