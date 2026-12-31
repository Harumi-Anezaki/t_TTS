# Text-to-Speech (TTS) Application

A Windows desktop application that converts text into audio files (MP3 / WAV) or an interactive HTML player with word-level synchronized highlighting using multiple TTS engines.

[English](README.md) | [日本語](README.ja.md) | [简体中文](README.zh-CN.md)

<!-- readme-demo:demo:start -->

![Demo: choose a voice, type text, set the speed and save it as a highlighted HTML player](docs/images/demo.gif)

<!-- readme-demo:demo:end -->

## Features

- **Interactive HTML Player Export**: When using `Edge-TTS`, exports a self-contained single HTML file with Base64-embedded audio. Supports real-time fluorescent yellow word highlighting, auto-scrolling, and click-to-seek playback from any word.
- **Native Markdown & Mermaid Rendering**: HTML output renders headings (`#`), bold text (`**`), lists, **tables**, callouts (`<aside>`), and Mermaid diagrams cleanly in a Notion-inspired light mode layout without text clipping.
- **Multiple TTS Engines & High-Speed Export**: Switch between high-quality `Edge-TTS` (recommended, with male/female voice selection), `gTTS`, and offline `pyttsx3`. Supports playback speeds from `1.0x` to `3.0x` (defaults to `2.5x`).
- **Customizable Symbol Sanitization**: Automatically strips or replaces URLs, emojis, Mermaid code blocks, and unwanted symbols before speech synthesis while keeping the original Markdown formatting intact in the HTML view.
- **Smart Chunking & Auto Rate-Limit Pacing**: Supports direct text input or loading `.txt` files (UTF-8 / Shift_JIS auto-detection). Splits long text at natural sentence boundaries and automatically adjusts random wait intervals based on character count.
- **Fully Portable & Silent Execution**: Built with a modern `ttkbootstrap` dark mode UI and runs completely silently in the background without popping up console windows.

## Requirements

- **OS**: Windows 10 / 11 (64-bit)
- **No Pre-installed Python Required**: Initial setup automatically builds an isolated embedded Python 3.11 environment inside the local `bin/` folder without modifying system `PATH` variables or Windows registry keys.
- **Internet Connection**: Required during initial setup, `Edge-TTS` / `gTTS` synthesis, and CDN rendering of Markdown / Mermaid in exported HTML files (offline synthesis is supported via `pyttsx3` WAV output).

## Installation & Usage

### 1. Initial Setup (Run Once)
Double-click `setup.bat` in this folder.
This automatically downloads a lightweight embedded Python environment and installs all required dependencies into the local `bin/` folder.

### 2. Launching & Converting
1. Double-click `run.vbs` to launch the app silently on the left half of your desktop (use this file every time after initial setup).
2. Select the TTS engine, language, voice gender, output format (default: `HTML`), and playback speed (default: `2.5x`).
3. Type or paste text directly, or click `📁 ファイルを選択` (Select File) to load a text file.
4. Click `処理を開始して保存` (Start & Save) and choose a destination path to generate your output.

### 3. Uninstallation
To completely remove the application, simply delete this entire folder. Because the environment is fully portable, no leftover files or registry entries remain on your PC.

## Configuration

- **`sanitize_rules.json`**: Located in the repository root. Customize boolean flags for URL, emoji, and SSML symbol handling, as well as regex and literal string deletion/replacement rules (automatically regenerated with defaults if deleted).
- **Conversion Parameters**: Adjust chunk character length (default `1000`), inter-chunk wait range (min/max seconds), and playback speed (`1.0x`–`3.0x`) directly in the UI.

## Notes & Limitations

- Interactive HTML export and male/female voice selection are available only when the `Edge-TTS` engine is selected.
- Exported HTML files embed the audio track directly inside the file, while loading `marked.js` and `mermaid.js` from a CDN for Markdown and Mermaid rendering (an internet connection is recommended when viewing).
- If `Edge-TTS` encounters a `403` connection error due to Microsoft server token specification updates, close the app and re-run `setup.bat` to automatically upgrade `edge-tts` and other dependencies to the latest version.
- `gTTS` has strict rate limits; `Edge-TTS` is recommended for converting long texts.
- **For Developers**: Application source code resides in the `core/` directory (entry point: `core/main.pyw`). Edits take effect immediately on the next launch via `run.vbs`. Refer to `AGENTS.md` and `docs/SPEC.md` for architecture guidelines and detailed specifications.
