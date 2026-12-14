"""工资金额精度工具。"""
from decimal import Decimal,InvalidOperation,ROUND_HALF_UP
CENT=Decimal("0.01")

def to_decimal(value:object,*,allow_blank:bool=False)->Decimal|None:
    if value is None or (isinstance(value,str) and not value.strip()):
        if allow_blank: return None
        raise ValueError("金额为空，且当前字段不允许为空")
    if isinstance(value,bool): raise ValueError("布尔值不能作为金额")
    try: return Decimal(str(value).replace(",","").strip())
    except (InvalidOperation,ValueError) as exc: raise ValueError(f"无法识别金额：{value!r}") from exc

def quantize_money(value:Decimal)->Decimal:
    return value.quantize(CENT,rounding=ROUND_HALF_UP)
