from lab.canary import StickyRouter


def test_existing_stable_session_stays_stable_when_rollout_expands():
    router = StickyRouter()
    assert router.assign("open-ticket") == "stable"

    router.set_percent(100)

    assert router.assign("open-ticket") == "stable"
    assert router.assign("new-ticket") == "canary"


def test_abort_drains_existing_canary_sessions_and_routes_new_sessions_to_stable():
    router = StickyRouter()
    router.set_percent(100)
    assert router.assign("ticket-z") == "canary"
    assert router.assign("ticket-a") == "canary"

    assert router.abort() == ["ticket-a", "ticket-z"]
    assert router.canary_percent == 0
    assert router.assign("ticket-a") == "canary"
    assert router.assign("new-ticket") == "stable"

    router.end_session("ticket-a")
    assert router.assign("ticket-a") == "stable"
