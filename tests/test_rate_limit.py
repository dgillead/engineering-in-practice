from app.ui.rate_limit import SessionRateLimiter, ApiCooldown

def test_allows_requests_within_limit():
    limiter = SessionRateLimiter(
        limit=3,
        window_seconds=60
    )

    assert limiter.allow("session-1")
    assert limiter.allow("session-1")
    assert limiter.allow("session-1")
    assert not limiter.allow("session-1")


def test_sessions_have_independent_limits():
    limiter = SessionRateLimiter(
        limit=1,
        window_seconds=60
    )

    assert limiter.allow("session-1")
    assert not limiter.allow("session-1")

    assert limiter.allow("session-2")


def test_limit_resets_after_window():
    current_time = [100.0]

    limiter = SessionRateLimiter(
        limit=1,
        window_seconds=60,
        clock=lambda: current_time[0]
    )

    assert limiter.allow("session-1")
    assert not limiter.allow("session-1")

    current_time[0] += 61

    assert limiter.allow("session-1")


def test_rejects_missing_session_identity():
    limiter = SessionRateLimiter()

    assert not limiter.allow("")

def test_api_cooldown_expires():
    current_time = [100.0]

    cooldown = ApiCooldown(
        duration_seconds=30,
        clock=lambda: current_time[0]
    )

    assert not cooldown.active()

    cooldown.start()
    assert cooldown.active()

    current_time[0] += 29
    assert cooldown.active()

    current_time[0] += 1
    assert not cooldown.active()