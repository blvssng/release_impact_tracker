"""Rule-based grouping of label names. Single source of truth: the same patterns are loaded
into the database (ref.label_group) so the SQL models and these Python helpers agree.

The grouping is my own approximation from label names. Review and edit it as needed.
First matching pattern (lowest priority number) wins.
"""
import re

LABEL_GROUPS = [
    (r"island|\bemi\b", "IslandEMI", 1),
    (r"polydor|virgin|capitol|interscope|def jam|republic|vertigo|mercury|decca|geffen|motown|universal|umg", "Other UMG", 2),
]


def classify_label(label):
    """Return the label group for a label name (None means the API gave no label)."""
    if not label or not label.strip():
        return "Unknown"
    text = label.lower()
    for pattern, group, _ in sorted(LABEL_GROUPS, key=lambda g: g[2]):
        if re.search(pattern, text):
            return group
    return "Other label"
