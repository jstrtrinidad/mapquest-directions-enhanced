"""
3Bytes - Webex Teams notifications
==================================
Posts a trip summary to a Webex Teams room after every successful route.
Used by both the terminal app (graphhopper_enhanced.py) and the web app
(web_app.py), so the message looks the same everywhere.

SETUP
    1. Create a bot at https://developer.webex.com/my-apps -> "Create a Bot"
       and copy its access token.
    2. Add the bot to your Webex room, then get the room's ID
       (https://developer.webex.com/docs/api/v1/rooms/list-rooms).
    3. Put both in your .env file (never commit it):
           WEBEX_BOT_TOKEN=your_bot_token
           WEBEX_ROOM_ID=your_room_id
    Without these two values the app still works; it just skips Webex.

API USED
    POST https://webexapis.com/v1/messages
    Header:  Authorization: Bearer <WEBEX_BOT_TOKEN>
    Body:    {"roomId": "<WEBEX_ROOM_ID>", "markdown": "<message>"}
"""

import os

import requests

WEBEX_URL = "https://webexapis.com/v1/messages"
TIMEOUT = 10                                   # seconds before giving up on Webex
VEHICLE_NAMES = {"car": "Car", "bike": "Bicycle", "foot": "Walking"}


def get_settings():
    """Return (token, room_id) from the environment; empty strings when missing."""
    token = os.environ.get("WEBEX_BOT_TOKEN", "").strip()
    room = os.environ.get("WEBEX_ROOM_ID", "").strip()
    return token, room


def is_configured():
    """True when both the bot token and the room ID are set."""
    token, room = get_settings()
    return bool(token and room)


def build_summary(orig_name, dest_name, vehicle, distance, duration, eta, steps):
    """Build the Markdown trip summary that is posted to the Webex room."""
    return "\n".join([
        "**New trip from the 3Bytes Route Planner**",
        "- **From:** {}".format(orig_name),
        "- **To:** {}".format(dest_name),
        "- **Travel by:** {}".format(VEHICLE_NAMES.get(vehicle, vehicle)),
        "- **Distance:** {}".format(distance),
        "- **Duration:** {}".format(duration),
        "- **Arrive by:** {}".format(eta),
        "- **Steps:** {}".format(steps),
    ])


def send_message(markdown):
    """
    Post a Markdown message to the configured Webex room.
    Returns (result, message):
        True  -> sent
        False -> Webex refused it or could not be reached (the app keeps running)
        None  -> Webex is not set up (no token or room ID), nothing was sent
    """
    token, room = get_settings()
    if not (token and room):
        return None, "Webex is not set up (add WEBEX_BOT_TOKEN and WEBEX_ROOM_ID to .env)."
    try:
        reply = requests.post(
            WEBEX_URL,
            headers={"Authorization": "Bearer " + token},
            json={"roomId": room, "markdown": markdown},
            timeout=TIMEOUT,
        )
    except requests.RequestException as err:
        return False, "Could not reach Webex: {}".format(type(err).__name__)
    if reply.status_code == 200:
        return True, "Trip summary sent to Webex."
    try:
        detail = reply.json().get("message", "")
    except ValueError:
        detail = ""
    if reply.status_code == 401:
        detail = "the bot token is wrong or expired"
    elif reply.status_code == 404:
        detail = "room not found - is the bot added to the room?"
    return False, "Webex error {}: {}".format(reply.status_code, detail or "unknown error")
