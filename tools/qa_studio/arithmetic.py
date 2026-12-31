"""Bounded exact arithmetic for QA examples. No execution of model or user code."""

import math
import re
from fractions import Fraction
from functools import lru_cache

TOKEN = re.compile(r"\d+(?:\.\d+)?|\.\d+|[a-z]+|\*\*|[()+*/!,%^\-]")
OPS = {"+": 1, "-": 1, "*": 2, "/": 2, "^": 4, "**": 4}
CURRENCY = re.compile(r"[₹$€£]")
GROUPED = re.compile(
    r"(?<![\d.,])(?:\d{1,3}(?:,\d{3})+|\d{1,2}(?:,\d{2})+,\d{3})(?![\d,])"
)


def bounded(value):
    if max(abs(value.numerator).bit_length(), value.denominator.bit_length()) > 640:
        raise ValueError("Result exceeds the supported size.")
    return value


def integer(value, cap=10000):
    if value.denominator != 1 or not 0 <= value <= cap:
        raise ValueError(f"Use an integer between 0 and {cap}.")
    return int(value)


def function(name, values):
    if len(values) == 1:
        x = values[0]
        if name == "abs":
            return abs(x)
        if name in ("fact", "factorial"):
            return Fraction(math.factorial(integer(x, 100)))
        if name == "sqrt" and x >= 0:
            root = Fraction(math.isqrt(x.numerator), math.isqrt(x.denominator))
            if root * root == x:
                return root
    if len(values) == 2:
        x, y = values
        if name in ("perm", "npr", "p", "comb", "ncr", "c"):
            n, r = integer(x), integer(y)
            if r > n:
                raise ValueError("The selection exceeds the population.")
            if name in ("perm", "npr", "p"):
                return Fraction(math.perm(n, integer(y, 100)))
            if min(r, n - r) <= 500:
                return Fraction(math.comb(n, r))
        if name == "mod" and y:
            return x % y
        if name == "round":
            scale = 10 ** integer(y, 12)
            whole, remainder = divmod(abs(x) * scale, 1)
            return Fraction(
                (whole + int(remainder >= Fraction(1, 2))) * (-1 if x < 0 else 1), scale
            )
    if values and name in ("sum", "mean", "avg", "min", "max"):
        if name in ("min", "max"):
            return min(values) if name == "min" else max(values)
        return sum(values) / (len(values) if name != "sum" else 1)
    raise ValueError("Unsupported function, arguments or non-exact root.")


class Parser:
    def __init__(self, source):
        if len(source) > 400 or len(set(CURRENCY.findall(source))) > 1:
            raise ValueError("Expression too long or mixed currencies.")
        text = source.lower().strip().translate(str.maketrans("×÷−", "*/-"))
        text = re.sub(r"(?<=\d)\s*x\s*(?=\d)", "*", text)
        text = re.sub(r"%\s*of\b", "% *", text)
        text = re.sub(r"\b(\d+)\s*([pc])\s*(\d+)\b", r"\2(\1,\3)", text)
        # Commas inside functions separate arguments. Write their numbers without grouping.
        if not re.search(r"[a-z]\s*\(", text):
            text = GROUPED.sub(lambda m: m[0].replace(",", ""), text)
        text = CURRENCY.sub("", text)
        self.tokens = []
        while text:
            match = TOKEN.match(text)
            if not match or len(self.tokens) >= 90 or len(match[0]) > 64:
                raise ValueError("Unknown symbol or input too large.")
            self.tokens.append(match[0])
            text = text[match.end() :].lstrip()
        self.tokens.reverse()

    def take(self, symbol):
        if self.tokens and self.tokens[-1] == symbol:
            self.tokens.pop()
            return True
        return False

    def expr(self, minimum=0):
        if not self.tokens:
            raise ValueError("Missing operand.")
        token = self.tokens.pop()
        if token in ("+", "-"):
            value = self.expr(3) * (-1 if token == "-" else 1)
        elif token == "(":
            value = self.expr()
            if not self.take(")"):
                raise ValueError("Missing closing parenthesis.")
        elif token.isalpha() and self.take("("):
            args = [self.expr()]
            while self.take(","):
                args.append(self.expr())
            if not self.take(")"):
                raise ValueError("Missing closing parenthesis.")
            value = bounded(function(token, args))
        elif token[0].isdigit() or token.startswith("."):
            value = Fraction(token)
        else:
            raise ValueError("Expected a number.")
        if self.take("!"):
            value = function("fact", [value])
        if self.take("%"):
            value /= 100
        while self.tokens and OPS.get(self.tokens[-1], -1) >= minimum:
            op = self.tokens.pop()
            rhs = self.expr(OPS[op] + int(op not in ("^", "**")))
            if op == "+":
                value += rhs
            elif op == "-":
                value -= rhs
            elif op == "*":
                value *= rhs
            elif op == "/":
                if not rhs:
                    raise ValueError("Division by zero.")
                value /= rhs
            else:
                if not value and rhs <= 0:
                    raise ValueError("Undefined power.")
                power = integer(abs(rhs), 100)
                value **= -power if rhs < 0 else power
            bounded(value)
        return value


@lru_cache(maxsize=512)
def calculate(source: str) -> Fraction:
    parser = Parser(source)
    result = parser.expr()
    if parser.tokens:
        raise ValueError("Extra tokens.")
    return bounded(result)


def display(x):
    if x.denominator == 1:
        return str(x.numerator)
    for digits in range(1, 13):
        scaled = abs(x) * 10**digits
        if scaled.denominator == 1:
            s = str(int(scaled)).zfill(digits + 1)
            return ("-" if x < 0 else "") + s[:-digits] + "." + s[-digits:]
    return str(x)
