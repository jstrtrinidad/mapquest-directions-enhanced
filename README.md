# 3Bytes – Enhanced Graphhopper Directions

[![Tests](https://github.com/jstrtrinidad/mapquest-directions-enhanced/actions/workflows/tests.yml/badge.svg)](https://github.com/jstrtrinidad/mapquest-directions-enhanced/actions/workflows/tests.yml)

DEVASC Project Activity 3, Option 1: feature enhancements of the Lab 4.9.2 application
("Integrate a REST API in a Python Application"). The lab now uses the **Graphhopper** API,
which replaced MapQuest, so the repository name still says "mapquest".

The app takes a starting location, a destination and a vehicle (car, bike, foot) and shows
the distance, duration, arrival time and turn-by-turn directions. Only places in
mainland Luzon can be used (see `LUZON_POLYGON` in `app/graphhopper_enhanced.py`). It runs in two ways:

| Version | File | How it looks |
|---|---|---|
| Terminal | `app/graphhopper_enhanced.py` | Coloured text in the VS Code / PowerShell terminal |
| Web | `app/web_app.py` + `app/templates/index.html` | Browser page with a map, served on your own computer |

Both versions use the same functions, so a fix in `app/graphhopper_enhanced.py` fixes both.

## Setup

1. Install Python 3.10 or newer.
2. Install the libraries:
   ```
   pip install -r requirements.txt
   ```
3. Get a free API key at https://www.graphhopper.com/ (Dashboard → API Keys).
4. Give the app your key, in **one** of these ways:
   - Create a file named `.env` (no `.example`) in the top project folder (next to `README.md`) containing
     `GRAPHHOPPER_API_KEY=your_key_here`
   - or, in PowerShell: `$env:GRAPHHOPPER_API_KEY="your_key_here"`

   **Never put your key in `.env.example` or in a `.py` file** – those are pushed to GitHub.
   `.env` is listed in `.gitignore`, so it stays on your computer.
5. (Optional, for Webex notifications) Create a bot at https://developer.webex.com/my-apps,
   add the bot to your team's Webex room, and add two more lines to `.env`:
   ```
   WEBEX_BOT_TOKEN=your_bot_token
   WEBEX_ROOM_ID=your_room_id
   ```
   Without these, the app works normally and simply skips Webex.

## Run

Terminal version:
```
python app/graphhopper_enhanced.py
```
Commands that work at the prompts: `q` quit (any prompt), `h` trip history,
`u` change units (vehicle prompt), `r` re-type a place (match list), Ctrl+C exit.

Web version:
```
python app/web_app.py
```
Then open http://127.0.0.1:5000 in a browser. Press Ctrl+C in the terminal to stop the server.
The map needs an internet connection; the planner still works without it.

## Tests and CI/CD

The tests live in `tests/` and use **pytest**. Every Graphhopper call is faked, so the
tests need no API key and no internet. Run them from the top project folder:
```
python -m pytest
```
`.github/workflows/tests.yml` runs the same tests on GitHub Actions on every push and every
pull request. Branch protection on `main` requires the **pytest** check to pass, so a change
that breaks a test cannot be merged.

The `Jenkinsfile` defines the same pipeline for **Jenkins**: it checks GitHub for new commits
every minute (Poll SCM), installs the libraries and runs `python -m pytest`, publishing the
results as a JUnit report. Create a *Pipeline* job in Jenkins, choose *Pipeline script from SCM*,
and point it at this repository.

## Features

Enhancements over the lab code:
1. API key from `.env` / environment variable instead of hard-coded
2. Units: miles, kilometres or both
3. Colour-coded terminal output
4. Numbered, aligned directions table
5. Estimated arrival time
6. Trip history (`trip_history.json`, view with `h`)
7. Network errors and timeouts handled without crashing
8. Small documented functions for easy hand-over

Sprint 2 improvements (from QA test cases):
9. **Location confirmation** – top matches listed, user picks one; warning when a match does not contain what was typed
10. **API key checked at start-up** – a wrong key is reported immediately
11. **Stricter input** – invalid vehicles/units are re-asked; `kilometers`, `miles` etc. accepted; `q` works everywhere
12. **Clean exit on Ctrl+C** – no traceback
13. **Readable output** – wrapped instructions, m/ft for short distances, "4 days 5 hrs 18 mins" durations, directions shown 20 at a time
14. **Luzon only** – places outside mainland Luzon (Visayas, Mindanao, ferry islands, other countries) are rejected, since trips are by car, bike or foot
15. **Web UI** – browser version with a route map (Flask + Leaflet/OpenStreetMap)

Final deliverable additions:
16. **Webex Teams notifications** – every successful trip posts a summary (from, to, vehicle,
    distance, duration, arrival, steps) to the team's Webex room; the web page shows whether it was sent
17. **Directions table on the web page** – numbered No. / Instruction / Distance table
18. **Recent trips on the web page** – the last 5 trips, shared with the terminal app's history
19. **Jenkins pipeline** – `Jenkinsfile` runs the unit tests on every new commit

## Project files

| File | Purpose |
|---|---|
| `app/graphhopper_enhanced.py` | Main app and all shared functions (see the function index in its docstring) |
| `app/web_app.py` | Flask server: `/` page, `/api/geocode`, `/api/route`, `/api/history` |
| `app/webex_notify.py` | Posts trip summaries to the Webex Teams room |
| `Jenkinsfile` | Jenkins CI pipeline that runs the tests on every new commit |
| `app/templates/index.html` | Web page (HTML, CSS, JavaScript in one file) |
| `lab/graphhopper_parse-json_1.py` … `_7.py` | Original lab steps, kept for reference |
| `tests/` | pytest test cases (`conftest.py` holds the shared fakes) |
| `.github/workflows/tests.yml` | GitHub Actions pipeline that runs the tests |
| `pytest.ini` | Tells pytest where the tests are |
| `requirements.txt` | Python libraries to install |
| `.env.example` | Template showing the variable name – copy to `.env` |

## How to continue the project

- New terminal feature: add a function in `app/graphhopper_enhanced.py` and call it from `run()`.
- New web feature: add a route in `app/web_app.py` that reuses those functions, then update `app/templates/index.html`.
- Work on your own branch, open a pull request, and have a teammate review it before merging into `main`.

## Backlog (future enhancements)

- Warn before showing very long trips or routes that use ferries
- Plain-language routing errors (e.g. "No road route – the places may be separated by sea")
- Recover from a damaged `trip_history.json` instead of silently not saving
- Multi-stop trips (waypoints) and route options such as avoiding tolls
- Export directions to a file or share a link to the route
- Extend the service area (e.g. Mindoro or Visayas) with ferry-aware routing
