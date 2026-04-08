# LoioLog v2.0 — Advanced Kodi Log Manager

Kodi addon for viewing, filtering, searching, analyzing, and exporting Kodi logs.

## 🌟 What's New in v2.0 (The Architecture Update)
The entire core of LoioLog has been rebuilt from the ground up by a senior engineer to ensure unparalleled stability, memory efficiency, and extensibility.

* **Modular Architecture**: The monolithic `default.py` has been split into a robust `resources/lib` package (`parser`, `sanitizer`, `io_utils`, `analyzer`, `network`).
* **Zero-Memory-Bloat Tailing**: Introduced `io_utils.tail_file()` which reads logs backwards in binary chunks. You can now instantly view the end of a 500MB log file without freezing Kodi.
* **Intelligent Analyzer**: Automatically detects common Kodi failure patterns (Database Locks, Timeout connections, Missing Dependencies).
* **Network & Sharing Overhaul**: Upgraded the local HTTP server to output a modern, responsive HTML page with JavaScript-based real-time filtering. Log pastebin uploads now fallback gracefully to generic HTTP services if Termbin fails.
* **Comprehensive Test Coverage**: Included a mock-Kodi `tests/` directory ensuring regressions never see the light of day.
* **Advanced Sanitizer**: Robust regex engine now scrubs IPv4 addresses, MAC addresses, email addresses, and an expanded list of API/Bearer tokens to ensure user privacy when sharing logs online.

## Installation

### Option 1: From Kodi File Manager (Recommended)

1. Go to **Settings → File Manager → Add Source**
2. Enter the URL: `https://loioloio.github.io/loiolog/`
3. Name it `LoioLog Repo` and click OK
4. Go to **Settings → Addons → Install from ZIP**
5. Select `LoioLog Repo` → `repository.loiolog` → `repository.loiolog-1.0.0.zip`
6. Go to **Install from Repository → LoioLog Repository → Programs → LoioLog → Install**

### Option 2: Manual ZIP Install

1. Download `plugin.program.loiolog-2.0.0.zip` from [Releases](https://github.com/loioloio/loiolog/releases)
2. In Kodi: **Settings → Addons → Install from ZIP** → select the downloaded file

## Features

![Features](screenshots/features.png)

## Settings

![Settings](screenshots/settings.png)

## Requirements

- Kodi 19 (Matrix) or newer
- Python 3

Available in English and Spanish.

## Support

[Open an issue](https://github.com/loioloio/loiolog/issues) on GitHub.
