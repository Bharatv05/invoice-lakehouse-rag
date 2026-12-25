from src.search import find_vendor


def test_find_vendor():
    assert find_vendor("What is V004's late penalty?") == "V004"
    assert find_vendor("what is the penalty for v004?") == "V004"
    assert find_vendor("What is the late penalty?") is None
    assert find_vendor("Compare V001 and V004") is None
