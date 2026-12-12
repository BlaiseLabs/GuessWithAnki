from types import SimpleNamespace
from guesswithanki.core.model import set_profile
from guesswithanki.core.stats import format_hint
from guesswithanki import ui


def test_format_hint_japanese():
    pf = set_profile("japanese")
    w = {"guessable": True, "fresh": [("天:てん", 2), ("気:き", 2)], "spaced": []}
    hint = format_hint(w, pf)
    assert "天 (" in hint and "気 (" in hint
    assert "seen 2 cards ago" in hint
    assert "てんき" not in hint
    assert "weather" not in hint


def test_format_hint_singular_and_not_guessable():
    pf = set_profile("english")
    assert format_hint({"guessable": False, "fresh": [("employ", 1)]}, pf) == ""
    hint = format_hint({"guessable": True, "fresh": [("employ", 1)], "spaced": []}, pf)
    assert "employ" in hint
    assert "seen 1 card ago" in hint


def test_card_will_show_hook(monkeypatch):
    ui._hints.clear()
    ui._hints["101"] = "電 (electric) and 気 (spirit) seen 2 cards ago"
    monkeypatch.setattr(ui, "cfg", lambda: {"show_hint": True})

    new_card = SimpleNamespace(id=101, type=0)
    review_card = SimpleNamespace(id=101, type=2)
    other_card = SimpleNamespace(id=999, type=0)

    # Front of guessable new card -> shows hint
    out = ui.on_card_will_show("<div>電気</div>", new_card, "reviewQuestion")
    assert "guesswithanki-hint" in out
    assert "seen 2 cards ago" in out

    # Back of card -> no hint
    assert ui.on_card_will_show("<div>電気</div>", new_card, "reviewAnswer") == "<div>電気</div>"

    # Already studied card -> no hint
    assert ui.on_card_will_show("<div>電気</div>", review_card, "reviewQuestion") == "<div>電気</div>"

    # Non-guessable card -> no hint
    assert ui.on_card_will_show("<div>水</div>", other_card, "reviewQuestion") == "<div>水</div>"

    # Setting turned off -> no hint
    monkeypatch.setattr(ui, "cfg", lambda: {"show_hint": False})
    assert ui.on_card_will_show("<div>電気</div>", new_card, "reviewQuestion") == "<div>電気</div>"
