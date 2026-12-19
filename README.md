# Amateur Radio License Test Practice GUI

## Overview

- **Purpose:** Simple GUI for practicing the Canadian Amateur Radio basic license test faster than the official online practice test.
- **Features:** Randomized questions, answer tracking, and small calculators for common test topics.

## Requirements

- **Python:** `Python 3.10+` (any recent 3.x should work).
- **GUI toolkit:** `tkinter` (bundled on Windows; on Linux install the system `python3-tk` package).

## Setup

```powershell
uv sync
.venv\Scripts\activate
```

## Run

From the project root run:

```powershell
python src/amateurRadioGUI/main.py
```

aRG will ask you whether you want to download the question pack.

## Usage

- **Select an answer:** click a radio button or press keys `1`–`4` to choose an option.
- **Check / Next:** press `Enter` to either check the current selection or advance to the next question.
- **Open calculators:** click the `Open Calculators` button to access the small calculators panel.

## Saved output

- **Answers:** saved in files named like `user_answers_<timestamp>.txt` inside `src/amateurRadioGUI/data/user_answers/` (example: [src/amateurRadioGUI/data/user_answers/user_answers_20260609_152050.txt](src/amateurRadioGUI/data/user_answers/user_answers_20260609_152050.txt)). There's no option to reload from a saved file yet.

## French support

Is partial French support for the questions.

The questions will be in French, but the UI will still be in English. To enable this, set `"french_mode": true` in `src/amateurRadioGUI/config/config.json`.
