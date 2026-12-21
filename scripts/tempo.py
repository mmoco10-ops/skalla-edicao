"""Conversão segundos <-> frames com a taxa real do vídeo (ex.: '30000/1001', '30/1')."""
from fractions import Fraction
def fps(rate: str) -> Fraction:
    return Fraction(rate)
def s2f(s: float, rate: str) -> int:
    return round(Fraction(s).limit_denominator(10**6) * fps(rate))
def f2s(f: int, rate: str) -> float:
    return float(f / fps(rate))
def tc(s: float) -> str:
    m, r = divmod(s, 60); return f"{int(m)}:{r:05.2f}"
