from qts.brokers.policy import POLICIES


P = POLICIES["kr_retail_basic"]
L = POLICIES["kr_retail_leveraged_index"]


def test_stocks_allowed_unknown_blocked():
    assert P.check_buy("AAPL")[0]
    assert not P.check_buy("NVDL")[0]          # single-stock leveraged ETF: not on the allowlist
    assert not P.check_buy("SQQQ")[0]          # inverse: not on the allowlist


def test_leverage_and_plain_etf_flags():
    assert not P.check_buy("TQQQ")[0] and L.check_buy("TQQQ")[0]
    assert not P.check_buy("SHY")[0] and L.check_buy("SHY")[0]


def test_broker_metadata_cross_check():
    ok = {"securityType": "STOCK", "isCommonShare": True, "status": "ACTIVE", "leverageFactor": None}
    assert P.check_buy("AAPL", ok)[0]
    assert not P.check_buy("AAPL", {**ok, "securityType": "ETN"})[0]
    assert not P.check_buy("AAPL", {**ok, "isCommonShare": False})[0]
    assert not P.check_buy("AAPL", {**ok, "leverageFactor": "2.0"})[0]
    assert not L.check_buy("TQQQ", {"securityType": "FOREIGN_ETF", "status": "ACTIVE", "leverageFactor": "-3.0"})[0]
    assert L.check_buy("TQQQ", {"securityType": "FOREIGN_ETF", "status": "ACTIVE", "leverageFactor": "3.0"})[0]
    assert not P.check_buy("AAPL", ok, [{"warningType": "INVESTMENT_RISK"}])[0]
    assert P.check_buy("AAPL", ok, [{"warningType": "VI_STATIC"}])[0]       # VI is informational
