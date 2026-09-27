"""Evaluate the coding sheet's formulas without a spreadsheet program.

Covers only what scripts/build_coding_sheet.py writes: IF, IFERROR, AND, OR, LEFT,
ISNUMBER, SEARCH, COUNTIF, COUNTIFS, INDEX, MATCH, VLOOKUP, COUNT, MEDIAN, MIN, MAX,
SQRT, arithmetic, comparison and '&', following Excel's rules for blank cells,
case-insensitive text and criteria strings.
"""
import math
import re
import statistics
from datetime import date, datetime

from openpyxl.utils import column_index_from_string, get_column_letter

EPOCH = datetime(1899, 12, 30)
TOKENS = re.compile(r"""
    (?P<ws>\s+)
  | (?P<str>"(?:[^"]|"")*")
  | (?P<ref>(?:(?:'[^']+'|[A-Za-z_][A-Za-z0-9_]*)!)?(?:\$?[A-Z]{1,3}:\$?[A-Z]{1,3}|\$?[A-Z]{1,3}\$?[0-9]+))
  | (?P<func>[A-Z][A-Z0-9.]*(?=\())
  | (?P<num>[0-9]+(?:\.[0-9]+)?(?:[eE][-+]?[0-9]+)?)
  | (?P<op><>|<=|>=|[-+*/^&=<>(),])
""", re.X)


class XLError(Exception):
    pass


def tokenise(formula):
    pos, out = 0, []
    while pos < len(formula):
        m = TOKENS.match(formula, pos)
        if not m:
            raise ValueError(f"cannot read {formula[pos:pos + 25]!r}")
        pos = m.end()
        if m.lastgroup != "ws":
            out.append((m.lastgroup, m.group()))
    return out


class Parser:
    """Excel precedence: comparison < & < + - < * / < ^ < unary minus."""

    def __init__(self, tokens):
        self.t, self.i = tokens, 0

    def peek(self):
        return self.t[self.i][1] if self.i < len(self.t) else None

    def take(self, expected=None):
        kind, value = self.t[self.i]
        if expected is not None and value != expected:
            raise ValueError(f"expected {expected!r}, found {value!r}")
        self.i += 1
        return kind, value

    def parse(self):
        node = self.binary(0)
        if self.i != len(self.t):
            raise ValueError(f"unexpected {self.peek()!r}")
        return node

    LEVELS = [("=", "<>", "<", ">", "<=", ">="), ("&",), ("+", "-"), ("*", "/"), ("^",)]

    def binary(self, level):
        if level == len(self.LEVELS):
            return self.unary()
        left = self.binary(level + 1)
        while self.peek() in self.LEVELS[level] and self.t[self.i][0] == "op":
            op = self.take()[1]
            left = ("bin", op, left, self.binary(level + 1))
        return left

    def unary(self):
        if self.peek() in ("-", "+") and self.t[self.i][0] == "op":
            op = self.take()[1]
            operand = self.unary()
            return ("neg", operand) if op == "-" else operand
        return self.primary()

    def primary(self):
        kind, value = self.take()
        if kind == "num":
            return ("num", float(value))
        if kind == "str":
            return ("str", value[1:-1].replace('""', '"'))
        if kind == "ref":
            sheet, _, a1 = value.rpartition("!")
            return ("ref", sheet.strip("'") or None, a1.replace("$", ""))
        if kind == "func":
            self.take("(")
            args = []
            if self.peek() != ")":
                args.append(self.binary(0))
                while self.peek() == ",":
                    self.take(",")
                    args.append(self.binary(0))
            self.take(")")
            return ("call", value, args)
        if value == "(":
            node = self.binary(0)
            self.take(")")
            return node
        raise ValueError(f"unexpected {value!r}")


def is_num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def to_num(v):
    if v is None:
        return 0
    if isinstance(v, bool):
        return int(v)
    if is_num(v):
        return v
    try:
        return float(v)
    except (TypeError, ValueError):
        raise XLError("#VALUE!") from None


def to_text(v):
    if v is None:
        return ""
    if isinstance(v, bool):
        return "TRUE" if v else "FALSE"
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v)


def truthy(v):
    if isinstance(v, str):
        raise XLError("#VALUE!")
    return bool(v)


def order(v):
    if isinstance(v, bool):
        return (2, v)
    if is_num(v):
        return (0, v)
    return (1, v.casefold())


def compare(a, b, op):
    if a is None and b is None:
        a = b = 0
    elif a is None:
        a = "" if isinstance(b, str) else (False if isinstance(b, bool) else 0)
    elif b is None:
        b = "" if isinstance(a, str) else (False if isinstance(a, bool) else 0)
    oa, ob = order(a), order(b)
    return {"=": oa == ob, "<>": oa != ob, "<": oa < ob, ">": oa > ob, "<=": oa <= ob, ">=": oa >= ob}[op]


def matches(value, crit):
    """COUNTIF criteria: plain values match by equality, '' matches blanks, '<0' compares."""
    if isinstance(value, XLError):
        return False
    if is_num(crit):
        return is_num(value) and value == crit
    m = re.fullmatch(r"(<=|>=|<>|<|>|=)?(.*)", to_text(crit), re.S)
    op, operand = m.group(1), m.group(2)
    try:
        number = float(operand)
    except ValueError:
        number = None
    if op is None or op == "=":
        if operand == "":
            return value is None or value == ""
        if number is not None and is_num(value):
            return value == number
        return isinstance(value, str) and value.casefold() == operand.casefold()
    if number is not None:
        return compare(value, number, op) if is_num(value) else op == "<>"
    return compare(to_text(value), operand, op)


class Range:
    def __init__(self, ev, sheet, a1):
        first, last = a1.split(":")
        self.ev, self.sheet = ev, sheet
        self.cols = list(range(column_index_from_string(first), column_index_from_string(last) + 1))
        self.rows = ev.wb[sheet].max_row

    def column(self, j=0):
        letter = get_column_letter(self.cols[j])
        return [self.ev.raw(self.sheet, f"{letter}{r}") for r in range(1, self.rows + 1)]


class Evaluator:
    def __init__(self, wb):
        self.wb, self.cache = wb, {}

    def raw(self, sheet, a1):
        """A cell's value, or an XLError instance; formulas evaluated once."""
        key = (sheet, a1)
        if key not in self.cache:
            v = self.wb[sheet][a1].value
            if isinstance(v, str) and v.startswith("="):
                try:
                    v = self.eval(Parser(tokenise(v[1:])).parse(), sheet)
                except XLError as e:
                    v = e
            elif isinstance(v, datetime):
                v = (v - EPOCH).total_seconds() / 86400
            elif isinstance(v, date):
                v = (datetime.combine(v, datetime.min.time()) - EPOCH).days
            self.cache[key] = v
        return self.cache[key]

    def value(self, sheet, a1):
        v = self.raw(sheet, a1)
        if isinstance(v, XLError):
            raise v
        return v

    def numbers(self, args, sheet):
        out = []
        for a in args:
            v = self.eval(a, sheet)
            if isinstance(v, Range):
                out += [x for j in range(len(v.cols)) for x in v.column(j) if is_num(x)]
            else:
                out.append(to_num(v))
        return out

    def eval(self, node, sheet):
        kind = node[0]
        if kind in ("num", "str"):
            return node[1]
        if kind == "ref":
            target = node[1] or sheet
            return Range(self, target, node[2]) if ":" in node[2] else self.value(target, node[2])
        if kind == "neg":
            return -to_num(self.eval(node[1], sheet))
        if kind == "bin":
            op, a, b = node[1], self.eval(node[2], sheet), self.eval(node[3], sheet)
            if op == "&":
                return to_text(a) + to_text(b)
            if op in ("+", "-", "*", "/", "^"):
                x, y = to_num(a), to_num(b)
                if op == "+":
                    return x + y
                if op == "-":
                    return x - y
                if op == "*":
                    return x * y
                if op == "/":
                    if y == 0:
                        raise XLError("#DIV/0!")
                    return x / y
                return x ** y
            return compare(a, b, op)
        name, args = node[1], node[2]
        ev = lambda a: self.eval(a, sheet)
        if name == "IF":
            branch = args[1] if truthy(ev(args[0])) else (args[2] if len(args) > 2 else None)
            return False if branch is None else ev(branch)
        if name == "IFERROR":
            try:
                return ev(args[0])
            except XLError:
                return ev(args[1])
        if name == "ISNUMBER":
            try:
                return is_num(ev(args[0]))
            except XLError:
                return False
        if name == "AND":
            return all(truthy(ev(a)) for a in args)
        if name == "OR":
            return any(truthy(ev(a)) for a in args)
        if name == "LEFT":
            return to_text(ev(args[0]))[:int(to_num(ev(args[1])))]
        if name == "SEARCH":
            i = to_text(ev(args[1])).casefold().find(to_text(ev(args[0])).casefold())
            if i < 0:
                raise XLError("#VALUE!")
            return i + 1
        if name in ("COUNTIF", "COUNTIFS"):
            pairs = [(ev(args[i]), ev(args[i + 1])) for i in range(0, len(args), 2)]
            columns = [(rng.column(), crit) for rng, crit in pairs]
            return sum(all(matches(col[r], crit) for col, crit in columns) for r in range(len(columns[0][0])))
        if name == "INDEX":
            col = ev(args[0]).column()
            return col[int(to_num(ev(args[1]))) - 1]
        if name == "MATCH":
            target, col = ev(args[0]), ev(args[1]).column()
            for i, v in enumerate(col, start=1):
                if not isinstance(v, XLError) and v is not None and compare(v, target, "="):
                    return i
            raise XLError("#N/A")
        if name == "VLOOKUP":
            target, rng, index = ev(args[0]), ev(args[1]), int(to_num(ev(args[2])))
            for i, v in enumerate(rng.column(0)):
                if not isinstance(v, XLError) and v is not None and compare(v, target, "="):
                    return rng.column(index - 1)[i]
            raise XLError("#N/A")
        if name == "COUNT":
            return len(self.numbers(args, sheet))
        if name in ("MEDIAN", "MIN", "MAX"):
            nums = self.numbers(args, sheet)
            if not nums:
                return 0
            return {"MEDIAN": statistics.median, "MIN": min, "MAX": max}[name](nums)
        if name == "SQRT":
            return math.sqrt(to_num(ev(args[0])))
        raise ValueError(f"unsupported function {name}")
