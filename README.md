# Hi, I'm Kevin 👋

I build things that run: an NBA game projection pipeline, an AI mock-interview app with voice, a Raspberry Pi photobooth that prints strips on thermal paper, and a portfolio where my commit history plays out as shots on a basketball court.

Mostly **Python** and **JavaScript**, with some C# / Unity on the side.

🌐 **Portfolio:** [kevmtbui.github.io](https://kevmtbui.github.io)

---

## 📊 By the numbers

| | |
|---|---|
| **100** | contributions in the last year |
| **12** | public repositories |
| **49** | commits on my NBA projection model, solo |
| **60** | commits on GrowFolio, a 3-person team build |
| **16 / 16** | Advent of Code 2026 stars so far (days 1–8, both parts) |
| **Daily** | GitHub Action that rebuilds my portfolio from my real commit history |

---

## 🛠️ Proof: what I've built

### [nba-projection-model](https://github.com/kevmtbui/nba-projection-model) · Python, DuckDB
End-to-end NBA game projections. A DuckDB-cataloged, hive-partitioned Parquet lakehouse (games, box scores, possessions) fed by `nba_api` and pbpstats with fallbacks, live slates filled from the scoreboard, schedule and The Odds API, and a 90-feature matchup vector per game built only from history before tip-off.

### [MockMate](https://github.com/kevmtbui/MockMate) · JavaScript, Python
AI mock interviewer. Upload a resume and a job description, get tailored behavioral or technical questions read aloud with Google Cloud TTS, answer by voice with live transcription, and get feedback on strengths and weaknesses. Accounts, saved resumes and interview history included.

### [kevmtbui.github.io](https://github.com/kevmtbui/kevmtbui.github.io) · JavaScript, CSS
My portfolio as a basketball arena. Every commit is a made shot, every empty month a miss. A pooled set of 40 SVG balls keeps the physics on a fixed budget, and a daily Action refreshes the data so the page never calls the GitHub API.

### [portable-pi-photobooth](https://github.com/kevmtbui/portable-pi-photobooth) · Python, hardware
Raspberry Pi photobooth: 4-photo strips, dithered for thermal paper and printed over USB ESC/POS. One GPIO button for taps and holds, live preview on a 480×320 framebuffer, warm-head print pacing and a stress-test suite. Enclosure CAD included.

### [GrowFolio](https://github.com/kevmtbui/Growfolio) · Python, JavaScript
Chrome extension investment advisor. LSTM models for short-term buy/sell/hold signals, Gemini for plain-language explanations and retirement allocations, and live prices from Finnhub.

### [DeProductify](https://github.com/kevmtbui/DeProductify) · Python
An anti-productivity agent: screen capture, OCR and Gemini detect when you're focused, then cover it with a curated "aesthetic" overlay. Silly premise, real pipeline.

<details>
<summary>More</summary>

- [AdventOfCode2026](https://github.com/kevmtbui/AdventOfCode2026): daily solutions in Python
- [Pixel-Runner](https://github.com/kevmtbui/Pixel-Runner): 2D Unity platformer with enemies, ladders and multiple levels
- [DataViz](https://github.com/kevmtbui/DataViz): small data visualization web app ([live](https://dataviz-w66o.onrender.com))

</details>

---

## 🧰 Stack

`Python` `JavaScript` `DuckDB` `Parquet` `pandas` `Gemini API` `Google Cloud TTS` `Raspberry Pi` `Unity / C#` `GitHub Actions`
