"""Tests for the Webex Teams notification (webex_notify.py). Webex itself is always faked."""

import pytest
import requests

import graphhopper_enhanced as gh
import webex_notify
from conftest import BAGUIO, MANILA, make_path


class FakeReply:
    """Stands in for a requests.Response."""
    def __init__(self, status_code, body=None):
        self.status_code = status_code
        self._body = body

    def json(self):
        if self._body is None:
            raise ValueError("no JSON")
        return self._body


@pytest.fixture
def webex_set_up(monkeypatch):
    monkeypatch.setenv("WEBEX_BOT_TOKEN", "test-token")
    monkeypatch.setenv("WEBEX_ROOM_ID", "test-room")


@pytest.fixture
def fake_post(monkeypatch):
    """Record what would be sent to Webex and answer with fake_post.reply."""
    class FakePost:
        reply = FakeReply(200, {"id": "msg-1"})
        calls = []

        def __call__(self, url, headers=None, json=None, timeout=None):
            self.calls.append({"url": url, "headers": headers, "json": json, "timeout": timeout})
            if isinstance(self.reply, Exception):
                raise self.reply
            return self.reply

    fake = FakePost()
    fake.calls = []
    monkeypatch.setattr(webex_notify.requests, "post", fake)
    return fake


def test_not_configured_sends_nothing(fake_post):
    sent, message = webex_notify.send_message("hello")
    assert sent is None
    assert "not set up" in message
    assert fake_post.calls == []


def test_sends_markdown_to_the_room(webex_set_up, fake_post):
    sent, message = webex_notify.send_message("**hello**")
    assert sent is True
    call = fake_post.calls[0]
    assert call["url"] == "https://webexapis.com/v1/messages"
    assert call["headers"]["Authorization"] == "Bearer test-token"
    assert call["json"] == {"roomId": "test-room", "markdown": "**hello**"}
    assert call["timeout"] == webex_notify.TIMEOUT


@pytest.mark.parametrize("status, text", [
    (401, "bot token is wrong"),
    (404, "is the bot added to the room"),
    (500, "Webex error 500"),
])
def test_webex_errors_are_explained(webex_set_up, fake_post, status, text):
    fake_post.reply = FakeReply(status, {"message": "nope"})
    sent, message = webex_notify.send_message("hi")
    assert sent is False
    assert text in message


def test_network_failure_does_not_crash(webex_set_up, fake_post):
    fake_post.reply = requests.ConnectionError("offline")
    sent, message = webex_notify.send_message("hi")
    assert sent is False
    assert "Could not reach Webex" in message


def test_summary_contains_the_trip():
    text = webex_notify.build_summary("Manila", "Baguio", "car", "260.6 km", "3 hrs 24 mins", "5:30 PM", 42)
    for part in ("Manila", "Baguio", "Car", "260.6 km", "3 hrs 24 mins", "5:30 PM", "42"):
        assert part in text


def test_notify_webex_uses_the_chosen_units(webex_set_up, fake_post):
    sent, _ = gh.notify_webex(MANILA, BAGUIO, "car", "km", make_path(260_619, 12_289_673))
    assert sent is True
    body = fake_post.calls[0]["json"]["markdown"]
    assert "260.6 km" in body
    assert "3 hrs 24 mins" in body
