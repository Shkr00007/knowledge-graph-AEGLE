def compute_confidence(base: float, risk: float):
    return round(max(0.05, base - risk), 2)

def compute_hallucination_risk(signals_found: int, signals_expected: int):
    if signals_expected == 0:
        return 0.8
    return round(1.0 - (signals_found / signals_expected), 2)
