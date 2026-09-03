from rhb.token_budget import TokenLedger, get_budget, nightly_window


def test_ledger_remaining():
    start, end = nightly_window()
    ledger = TokenLedger(
        window_start=start.isoformat(), window_end=end.isoformat(), budget=get_budget()
    )
    ledger.record(1000, source="test")
    assert ledger.remaining == ledger.budget - 1000
    assert ledger.used == 1000
