"""Failure replay remembers which control worked and retries at most once."""

from freefall.extras import failure


def test_retry_once_only_for_safe_refusals_and_once():
    assert failure.retry_once("stale_target", 0) is True
    assert failure.retry_once("no_target_app", 0) is True
    assert failure.retry_once("stale_target", 1) is False
    assert failure.retry_once(None, 0) is False
    assert failure.retry_once("denied: needs approval", 0) is False
    assert failure.retry_once("timed_out_after_post", 0) is False


def test_click_memory_remembers_and_suggests(tmp_path):
    store = failure.ClickMemory(tmp_path)
    assert store.suggest("Preview", "Save") is None
    store.remember("Preview", "Save", "AXButton")
    store.remember("preview", "  save ", "AXButton")
    known = store.suggest("Preview", "Save")
    assert known == {"role": "AXButton", "label": "Save", "wins": 2}
    assert store.suggest("Mail", "Save") is None
    assert store.forget("Preview", "Save") is True
    assert store.forget("Preview", "Save") is False
    assert store.controls() == {}


def test_replay_plan_retries_with_known_control(tmp_path):
    store = failure.ClickMemory(tmp_path)
    store.remember("Preview", "Save", "AXButton")
    plan = store.replay_plan("Preview", "Save", "stale_target", 0)
    assert plan["retry"] is True
    assert plan["control"]["role"] == "AXButton"
    assert "fresh screenshot" in plan["reason"]
    assert store.replay_plan("Preview", "Save", "stale_target", 1)["retry"] is False
    assert store.replay_plan("Preview", "Save", "denied", 0)["retry"] is False


def test_click_memory_is_capped_and_survives_reload(tmp_path):
    store = failure.ClickMemory(tmp_path)
    for n in range(failure.MAX_ENTRIES + 5):
        store.remember("App", f"Button {n}", "AXButton")
    rows = failure.ClickMemory(tmp_path).controls()
    assert len(rows) == failure.MAX_ENTRIES
