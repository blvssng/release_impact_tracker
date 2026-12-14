"""An artist profile: everything the dashboards need to say about one artist, in one object."""
from dataclasses import dataclass, field
from datetime import date
from statistics import median
from typing import List, Optional


@dataclass(frozen=True)
class ReleaseSummary:
    title: str
    release_date: date
    record_type: str
    label_group: str
    uplift_ratio: Optional[float]
    analysable: bool


@dataclass
class ArtistProfile:
    artist_id: int
    name: str
    nb_fan: Optional[int] = None
    avg_daily_views_90d: Optional[float] = None
    views_per_1k_fans: Optional[float] = None
    segment: Optional[str] = None
    momentum_pct: Optional[float] = None
    releases: List[ReleaseSummary] = field(default_factory=list)

    @property
    def analysed(self):
        return [r for r in self.releases if r.analysable and r.uplift_ratio is not None]

    @property
    def median_uplift(self):
        vals = [r.uplift_ratio for r in self.analysed]
        return round(median(vals), 2) if vals else None

    def summary(self):
        """A plain-language paragraph for stakeholders."""
        parts = []
        if self.nb_fan is not None and self.avg_daily_views_90d is not None:
            parts.append(f"{self.name} has {self.nb_fan:,} Deezer fans and about {self.avg_daily_views_90d:,.0f} "
                         f"Wikipedia views a day over the last 90 days ({self.segment}).")
        else:
            parts.append(f"{self.name}: not enough attention data to describe the audience yet.")
        n = len(self.analysed)
        if n:
            parts.append(f"Across {n} analysed release{'s' if n != 1 else ''}, first-week attention is typically "
                         f"{self.median_uplift:.2f}x the usual level.")
        else:
            parts.append("No release has a usable measurement window yet.")
        if self.momentum_pct is not None:
            parts.append(f"Attention is {self.momentum_pct:+.0f}% against the previous 28 days.")
        return " ".join(parts)
