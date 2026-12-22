"""Asloria Expedition Travel v0.2. Test-only travel and recovery model."""
from bisect import bisect_right
from dataclasses import dataclass, replace
from fractions import Fraction
from typing import Callable

PACE = {"cautious": Fraction(3, 4), "normal": Fraction(1), "hurried": Fraction(5, 4)}
TERRAIN = {"road": Fraction(1), "open": Fraction(9, 10),
           "rough": Fraction(3, 4), "extreme": Fraction(1, 2)}
HARDSHIP = {-2, 0, 2, 4}
HAZARDS = {10, 13, 16, 19}
COLLAPSING = 5
FLOOR_THRESHOLDS = (7, 14, 21)


@dataclass(frozen=True)
class Traveler:
    name: str
    bonus: int
    fatigue: int = 0
    field_nights: int = 0
    water_hours: int = 0
    food_hours: int = 0
    water_deprived: bool = False
    food_deprived: bool = False
    food_dawns: int = 0

    def __post_init__(self):
        if self.bonus > 7 or not 0 <= self.fatigue <= COLLAPSING:
            raise ValueError("Invalid save bonus or Fatigue level")


@dataclass(frozen=True)
class Deprivation:
    food_hours: int = 48
    water_hours: int = 24
    food_cadence: int = 1  # Test alternative: 2 applies on the first eligible dawn, then every second dawn.
    # Inputs represent whole 24-hour supply windows; a full day with both adequate clears active deprivation.

    def __post_init__(self):
        if min(self.food_hours, self.water_hours, self.food_cadence) <= 0:
            raise ValueError("Deprivation thresholds and cadence must be positive")


@dataclass(frozen=True)
class Exposure:
    cause: str
    dc: int
    hour: Fraction


@dataclass(frozen=True)
class Camp:
    food: bool = True
    water: bool = True
    sheltered: bool = True
    no_active_threat: bool = True
    secure: bool = False
    sleep_hours: int = 6
    other_hours: Fraction = Fraction(0)


@dataclass(frozen=True)
class Day:
    hours: Fraction
    pace: str = "normal"
    hardships: tuple[tuple[str, int], ...] = ()
    exposures: tuple[Exposure, ...] = ()
    camp: Camp = Camp()


@dataclass(frozen=True)
class Check:
    name: str
    kind: str
    cause: str
    hour: Fraction
    dc: int
    roll: int
    total: int
    failed: bool
    before: int
    after: int


@dataclass(frozen=True)
class Leg:
    party: tuple[Traveler, ...]
    hours: Fraction
    checks: tuple[Check, ...]
    dawn_gains: tuple[str, ...]
    dominant: tuple[str, int]
    halted: str | None


def floor_for(nights: int, thresholds=FLOOR_THRESHOLDS) -> int:
    return bisect_right(thresholds, nights)


def march_schedule(hours, pace="normal", adjustment=0):
    hours = Fraction(hours)
    if not 0 <= hours <= 24 or pace not in PACE or adjustment not in HARDSHIP:
        raise ValueError("Invalid daily hours, pace, or dominant hardship")
    first = 6 if pace == "hurried" else 10
    return tuple((hour, 10 + 3 * index + adjustment)
                 for index, hour in enumerate(range(first, int(hours) + 1, 2)))


def progress(hours, pace="normal", terrain="road"):
    """Relative distance. The absolute hourly distance is an open rule."""
    return Fraction(hours) * PACE[pace] * TERRAIN[terrain]


def failure_probability(dc, bonus):
    if bonus > 7:
        raise ValueError("The save bonus is capped at +7")
    return Fraction(min(20, max(0, dc - bonus - 1)), 20)


def dominant_hardship(hardships, exposure_causes):
    if any(value not in HARDSHIP for _, value in hardships):
        raise ValueError("Hardship must use an approved adjustment")
    eligible = ((cause, amount) for cause, amount in hardships if cause not in exposure_causes)
    return max(eligible, key=lambda item: item[1], default=("ordinary", 0))


def add_level(traveler):
    return replace(traveler, fatigue=min(COLLAPSING, traveler.fatigue + 1))


def dawn(traveler, rule=Deprivation()):
    water = traveler.water_deprived or traveler.water_hours >= rule.water_hours
    food = traveler.food_deprived or traveler.food_hours >= rule.food_hours
    food_dawns = traveler.food_dawns + 1 if food else 0
    applies = water or (food and (food_dawns - 1) % rule.food_cadence == 0)
    updated = replace(traveler, water_deprived=water, food_deprived=food, food_dawns=food_dawns)
    return add_level(updated) if applies else updated


def resolve_leg(party, day: Day, roll: Callable[[str, str, str, Fraction], int], rule=Deprivation(), *,
                carriers=(), before_block=None):
    """Dawn, then exposure/march checks in time order. All travelers check at a shared timestamp.

    Without a transport plan, one collapse halts the leg at that point.
    A declared exposure owns its cause for the day, including at the march check.
    """
    party = tuple(party)
    if not party or len({traveler.name for traveler in party}) != len(party):
        raise ValueError("A leg needs a party with distinct traveler names")
    carriers = frozenset(carriers)
    if carriers - {t.name for t in party}:
        raise ValueError("Only an active traveler can be a carrier")
    due = tuple(dawn(traveler, rule) for traveler in party)
    dawn_gains = tuple(new.name for old, new in zip(party, due, strict=True) if new.fatigue > old.fatigue)

    causes = {exposure.cause for exposure in day.exposures}
    if len(causes) != len(day.exposures):
        raise ValueError("Supply one resolved exposure per cause per day")
    if any(exposure.dc not in HAZARDS or not 0 <= exposure.hour <= day.hours for exposure in day.exposures):
        raise ValueError("Invalid exposure DC or time")
    dominant = dominant_hardship(day.hardships, causes)
    checks = []
    schedule = [(Fraction(hour), "march", dominant[0], dc)
                for hour, dc in march_schedule(day.hours, day.pace, dominant[1])]
    decisions = {hour - 2: dc for hour, _, _, dc in schedule} if before_block else {}
    schedule.extend((exposure.hour, "exposure", exposure.cause, exposure.dc) for exposure in day.exposures)

    party = list(due)
    if any(traveler.fatigue == COLLAPSING for traveler in party):
        return Leg(tuple(party), Fraction(0), (), dawn_gains, dominant, "collapse")
    for hour in sorted({event[0] for event in schedule} | decisions.keys()):
        # Exposure first for a timestamp tie, but finish the timestamp for
        # everyone before checking whether the group must stop.
        events = sorted(event for event in schedule if event[0] == hour)
        for _, kind, cause, dc in events:
            for index, traveler in enumerate(party):
                if traveler.fatigue == COLLAPSING:
                    continue
                die = roll(traveler.name, kind, cause, hour)
                if not 1 <= die <= 20:
                    raise ValueError("Fortitude requires a d20 result")
                total = die + traveler.bonus
                carrier = kind == "march" and traveler.name in carriers
                applied_dc = dc + (4 - dominant[1] if carrier else 0)
                failed = total < applied_dc
                result = add_level(traveler) if failed else traveler
                checks.append(Check(traveler.name, kind, "carrying" if carrier else cause, hour, applied_dc, die, total,
                                    failed, traveler.fatigue, result.fatigue))
                party[index] = result
        if any(traveler.fatigue == COLLAPSING for traveler in party):
            return Leg(tuple(party), hour, tuple(checks), dawn_gains, dominant, "collapse")
        if hour in decisions and not before_block(tuple(party), decisions[hour]):
            return Leg(tuple(party), hour, tuple(checks), dawn_gains, dominant, None)
    return Leg(tuple(party), Fraction(day.hours), tuple(checks), dawn_gains, dominant, None)


def rest_failures(hours, camp):
    reasons = []
    if Fraction(hours) + camp.other_hours > 16:
        reasons.append("under_8h_available")
    if camp.sleep_hours < 6:
        reasons.append("under_6h_sleep")
    for key in ("food", "water", "sheltered", "no_active_threat"):
        if not getattr(camp, key):
            reasons.append(key)
    return tuple(reasons)


def rest(traveler, hours, camp, *, thresholds=FLOOR_THRESHOLDS):
    reasons = rest_failures(hours, camp)
    tally = traveler.field_nights + int(not camp.secure)
    level = max(floor_for(tally, thresholds), traveler.fatigue - int(not reasons))
    resupplied = camp.food and camp.water
    return replace(
        traveler, fatigue=level, field_nights=tally,
        food_hours=0 if camp.food else traveler.food_hours + 24,
        water_hours=0 if camp.water else traveler.water_hours + 24,
        food_deprived=traveler.food_deprived and not resupplied,
        water_deprived=traveler.water_deprived and not resupplied,
        food_dawns=0 if resupplied else traveler.food_dawns,
    )


def long_rest(traveler, qualifying_days):
    if qualifying_days < 7:
        raise ValueError("A Long Rest requires seven qualifying days")
    # The seven days have adequate food and water by the safety test.
    return Traveler(traveler.name, traveler.bonus)
