import pytest
from chong_phieu import SlipStack


def test_single_slip():
    stack = SlipStack()
    stack.push("PX01")
    assert stack.size() == 1
    assert stack.is_empty() is False
    assert stack.peek() == "PX01"
    assert stack.pop() == "PX01"
    assert stack.is_empty() is True
    assert stack.size() == 0


def test_pop_empty_stack():
    stack = SlipStack()
    with pytest.raises(IndexError, match="ngăn xếp rỗng"):
        stack.pop()
    with pytest.raises(IndexError, match="ngăn xếp rỗng"):
        stack.peek()


def test_push_after_pop_all():
    stack = SlipStack()
    stack.push("PX01")
    stack.push("PX02")
    assert stack.pop() == "PX02"
    assert stack.pop() == "PX01"
    assert stack.is_empty() is True

    stack.push("PX03")
    assert stack.size() == 1
    assert stack.is_empty() is False
    assert stack.peek() == "PX03"
    assert stack.pop() == "PX03"


def test_peek_twice_consecutive():
    stack = SlipStack()
    stack.push("PX01")
    stack.push("PX02")
    assert stack.peek() == "PX02"
    assert stack.peek() == "PX02"
    assert stack.size() == 2
