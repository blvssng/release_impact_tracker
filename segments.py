"""Segment definitions as data. Loaded into ref.* tables so SQL and Python share one definition."""

# (min releases in prior 60 days, max releases in prior 60 days, segment name)
CADENCE_SEGMENTS = [
    (0, 0, "Standalone (no release in prior 60 days)"),
    (1, 1, "Follow-up (1 release in prior 60 days)"),
    (2, 999, "Busy campaign (2+ releases in prior 60 days)"),
]

# (attention at or above the median, fan base at or below the median, segment name)
OPPORTUNITY_SEGMENTS = [
    (True, True, "Growth opportunity"),
    (True, False, "Established"),
    (False, True, "Early stage"),
    (False, False, "Re-engage fans"),
]

MEANINGFUL_LIFT = 1.25     # first-week attention at least 25% above baseline


def cadence_segment(prior_releases_60d):
    for lo, hi, name in CADENCE_SEGMENTS:
        if lo <= prior_releases_60d <= hi:
            return name
    raise ValueError(prior_releases_60d)


def opportunity_segment(high_attention, small_fan_base):
    for hi_att, small, name in OPPORTUNITY_SEGMENTS:
        if hi_att == bool(high_attention) and small == bool(small_fan_base):
            return name
