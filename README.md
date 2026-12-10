<p align="center">
  <img src="assets/hero.svg" width="100%" alt="kevmtbui: ASCII portrait and GitHub stats">
</p>

<p align="center">
  <b>Math student at the University of Toronto</b> · Toronto, ON<br>
  Looking for a <b>Software Engineering internship</b>.<br>
  <a href="https://kevmtbui.github.io">Portfolio</a> · <a href="https://linkedin.com/in/kmtbui">LinkedIn</a> · <a href="https://github.com/kevmtbui?tab=repositories">Repositories</a>
</p>

## About

<table>
<tr>
<td width="62%" valign="top">

I like projects with a real input and a real output: NBA data in, game projections out. A resume in, a spoken mock interview out.

**Experience**<br>
🏎️ **Driverless Control**, UofT Formula Racing <sub>(Sep 2025 – now)</sub><br>
<sub>C++ controller and ROS2 control loop for the driverless car</sub><br>
💻 **Front-End Development Intern**, WinMagic <sub>(Nov 2022 – Apr 2023)</sub><br>
<sub>React dashboard and shared UI components used by 25+ employees</sub>

**Stack:** `Python` · `C++` · `JavaScript` · `SQL` · `FastAPI` · `React` · `DuckDB` · `Polars` · `PostgreSQL` · `ROS2`

</td>
<td width="38%" valign="top">

**By the numbers**

**10–15%** lower cross-track error over 100+ ROS2 sim runs<br>
**25–30%** lower latency in sim from a 60–120 Hz control loop<br>
**235** pytest tests, **85%** coverage on my NBA engine<br>
**40+** people have used MockMate

</td>
</tr>
</table>

## What I'm building

<img src="assets/focus.svg" width="100%" alt="nba-projection-model: currently testing and tuning the model">

Right now it's all the NBA model: running its projections against real results and adjusting the model based on what I find.

## Languages

<img src="assets/languages.svg" width="100%" alt="Languages across my public repositories">

## Projects

<img src="assets/timeline.svg" width="100%" alt="Timeline of my featured projects">

<table>
<tr>
<td width="50%" valign="top">

**[nba-projection-model](https://github.com/kevmtbui/nba-projection-model)**<br>
<sub>Python · SQL · DuckDB · Polars · pytest</sub>

Daily ETL of NBA play-by-play and box scores into hive-partitioned Parquet, a leakage-safe feature pipeline and a seeded Monte Carlo simulator for minutes and box scores. Four scheduled jobs pull live odds, re-check late scratches and send Discord alerts. Every pick is graded daily on a Parquet ledger.

</td>
<td width="50%" valign="top">

**[MockMate](https://github.com/kevmtbui/MockMate)**<br>
<sub>React · FastAPI · PostgreSQL · Gemini</sub>

Full-stack AI mock interviews, built solo and used by 40+ people. It turns an uploaded resume into tailored questions, reads them aloud and grades answers against rubrics. Validated LLM output with retries means malformed responses no longer crash a session.

</td>
</tr>
<tr>
<td valign="top">

**[kevmtbui.github.io](https://github.com/kevmtbui/kevmtbui.github.io)**<br>
<sub>JavaScript · SVG · GitHub Actions</sub>

My portfolio as a basketball arena. Every commit is a made shot. A pool of 40 SVG balls keeps the physics on a fixed budget, and a daily Action refreshes the data.

</td>
<td valign="top">

**[portable-pi-photobooth](https://github.com/kevmtbui/portable-pi-photobooth)**<br>
<sub>Python · Raspberry Pi · ESC/POS</sub>

Shoots 4-photo strips, dithers them for thermal paper and prints over USB. One GPIO button, a live framebuffer preview, warm-head print pacing and a stress-test suite.

</td>
</tr>
<tr>
<td valign="top">

**[GrowFolio](https://github.com/kevmtbui/Growfolio)**<br>
<sub>Python · FastAPI · PyTorch · Gemini</sub>

24-hour hackathon, team of 4. An LSTM ranks 3–5 tickers daily from moving-average and RSI features. I owned the FastAPI inference backend that serves scores and Gemini explanations to a browser extension.

</td>
<td valign="top">

**[DeProductify](https://github.com/kevmtbui/DeProductify)**<br>
<sub>Python · OpenCV · Tesseract OCR · Gemini</sub>

8-hour hackathon, team of 2. I built the real-time screen-capture pipeline: OCR and local heuristics classify windows, with Gemini as a fallback. Silly premise, real pipeline.

</td>
</tr>
</table>

## Last 30 days

<img src="assets/momentum.svg" width="100%" alt="Contributions over the last 30 days">

<sub>Cards refresh daily from my GitHub data via <code>scripts/build_cards.py</code>.</sub>
