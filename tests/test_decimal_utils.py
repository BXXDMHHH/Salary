from decimal import Decimal
import pytest
from core.decimal_utils import to_decimal,quantize_money

def test_half_up():
    assert quantize_money(Decimal("1.005"))==Decimal("1.01")
    assert quantize_money(Decimal("1.004"))==Decimal("1.00")

def test_blank_is_not_zero():
    with pytest.raises(ValueError): to_decimal("")
    assert to_decimal("",allow_blank=True) is None
