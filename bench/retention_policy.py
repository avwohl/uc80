"""Apply the program and benchmark tests to a single optimization."""

from dataclasses import dataclass
from math import prod
from statistics import geometric_mean


def general_pass(pairs):
    """Check the exact inclusive 1% boundary without rounding a displayed mean."""
    n = len(pairs)
    return bool(n) and (100**n * prod(a for a, _ in pairs) <= 99**n * prod(b for _, b in pairs))


CORE = [
    "aes256",
    "coremark",
    "crc16",
    "crc32",
    "crc8",
    "dhrystone",
    "fact32",
    "pi32",
    "puff",
    "sieve",
    "sieve-bit",
    "stdcbench",
    "zx0",
]
EXTRA = ["fact64", "linsolve", "mandel", "pi64"]
METRICS = {"speed": "cycles", "size": "image"}


@dataclass(frozen=True)
class Comparison:
    wins: int
    losses: int
    saving: float
    mean_pass: bool
    reach_pass: bool


def compare(pairs):
    """Each pair gives the measurement with the pass, then without it."""
    if not pairs or any(min(pair) <= 0 for pair in pairs):
        raise ValueError("expected positive measurements")
    wins = sum(a < b for a, b in pairs)
    return Comparison(
        wins,
        sum(a > b for a, b in pairs),
        1 - geometric_mean(a / b for a, b in pairs),
        general_pass(pairs),
        wins * 100 >= len(pairs),
    )


def benchmark_advantage(scored, real):
    """Compare products at a common power. Equal gains never trigger the rule."""
    if not scored or not real or any(min(pair) <= 0 for pair in (*scored, *real)):
        raise ValueError("expected positive measurements")
    n = len(real)
    enabled = prod(a for a, _ in real)
    disabled = prod(b for _, b in real)
    for a, b in scored:
        if 100 * a <= 95 * b and a**n * disabled < b**n * enabled:
            return True
    if not general_pass(scored):
        return False
    m = len(scored)
    return prod(a for a, _ in scored) ** n * disabled**m < prod(b for _, b in scored) ** n * enabled**m


def read_z80(records, trials):
    expected = {(key, mode, name) for key, mode in trials for name in CORE + EXTRA}
    rows = {}
    for row in records:
        key = row["trial"], row["mode"], row["program"]
        if (
            key in rows
            or key not in expected
            or row["status"] != "ok"
            or row["tier"] != ("core" if key[2] in CORE else "extended")
            or min(int(row[k]) for k in ("cycles", "image", "adjusted")) <= 0
        ):
            raise ValueError(f"invalid Z80 Bench result {key}")
        rows[key] = row
    if missing := expected - rows.keys():
        raise ValueError(f"missing Z80 Bench result {min(missing)}")
    return rows


def pairs(rows, enabled, disabled, mode, names, field):
    result = []
    for name in names:
        a, b = (rows[key, mode, name] for key in (enabled, disabled))
        if a["status"] != b["status"] or a["status"] not in ("PASS", "ok"):
            raise ValueError(f"failed comparison {name}/{mode}")
        result.append((int(a[field]), int(b[field])))
    return result


def decision(result, scored=None):
    """Check the active policy. The caller validates both inventories first."""
    real = result.unix
    if result.problems or not real:
        return "Invalid"
    if result.publication:
        return "Published"
    applications = len(result.independent) >= 3
    gain = prod(a for a, _ in real) < prod(b for _, b in real)
    if not gain and not applications:
        return "No gain"
    if gain and compare(real).reach_pass:
        return "Meets"
    if scored is None:
        return "Need Z80"
    if len(scored) != len(CORE):
        raise ValueError("incomplete scored Z80 Bench comparison")
    if benchmark_advantage(scored, real):
        # Application results alone can justify an option outside the presets.
        return "Opt-in" if applications else "Below reach"
    return "Applications" if applications else "Meets"


ACCEPTED = {"Meets", "Published", "Applications"}
