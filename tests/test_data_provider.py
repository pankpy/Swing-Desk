from datetime import datetime
from unittest.mock import patch

import pandas as pd

from trade_swing.data_provider import IST, MarketDataProvider, drop_unfinished_session, parse_symbols


def test_nse_symbol_is_sent_to_yahoo_with_ns_suffix():
    valid_frame = MarketDataProvider._demo_history("RELIANCE")

    with patch("yfinance.download", return_value=valid_frame) as download:
        histories, not_found = MarketDataProvider().fetch(["RELIANCE"])

    assert list(histories) == ["RELIANCE"]
    assert len(histories["RELIANCE"]) == len(valid_frame)
    assert not_found == []
    assert download.call_args.args[0] == "RELIANCE.NS"


def test_empty_response_and_failed_request_are_reported_as_not_found():
    with patch("yfinance.download", side_effect=[pd.DataFrame(), OSError("offline")]):
        histories, not_found = MarketDataProvider().fetch(["UNKNOWN", "TCS"])

    assert histories == {}
    assert not_found == ["UNKNOWN", "TCS"]


def test_demo_mode_makes_no_network_request():
    with patch("yfinance.download") as download:
        histories, not_found = MarketDataProvider().fetch(["reliance.ns"], demo=True)

    assert list(histories) == ["RELIANCE"]
    assert not_found == []
    download.assert_not_called()


def test_yahoo_ticker():
    assert MarketDataProvider._yahoo_ticker("kalyankjil") == "KALYANKJIL.NS"
    assert MarketDataProvider._yahoo_ticker("TCS.NS") == "TCS.NS"


def test_parse_symbols_normalises_and_removes_duplicates():
    assert parse_symbols(" tcs, TCS.NS,, infy ") == ["TCS", "INFY"]


def test_todays_bar_is_dropped_only_until_the_session_is_final():
    frame = pd.DataFrame({"Close": [1.0, 2.0]}, index=pd.to_datetime(["2026-03-02", "2026-03-03"]))

    assert len(drop_unfinished_session(frame, datetime(2026, 3, 3, 11, 0, tzinfo=IST))) == 1
    assert len(drop_unfinished_session(frame, datetime(2026, 3, 3, 16, 0, tzinfo=IST))) == 2
    assert len(drop_unfinished_session(frame, datetime(2026, 3, 4, 11, 0, tzinfo=IST))) == 2
