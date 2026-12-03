from src.scoring import score_current_ratio


def test_score_current_ratio():

    assert score_current_ratio(0.5) == 0
    assert score_current_ratio(0.9) == 25
    assert score_current_ratio(1.1) == 50
    assert score_current_ratio(1.5) == 75
    assert score_current_ratio(2.0) == 100