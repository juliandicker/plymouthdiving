#!/usr/bin/env python3
"""
coords.py — Coordinate conversion and validation utility
Plymouth Dive Site Database

Usage:
  Convert a single coordinate:
    python coords.py "50 17.092 N"
    python coords.py "50.28487 N"
    python coords.py "50 17 5.52 N"

  Compare two positions and calculate distance:
    python coords.py "50°17.092N, 003°58.119W" "50°17.105N, 003°58.134W"

  With site names for context:
    python coords.py "50°17.092N, 003°58.119W" "50°17.105N, 003°58.134W" --names "PSD" "Wrecksite"

Accepted input formats (north/south/east/west as N/S/E/W suffix or prefix):
  Decimal degrees (DD):           50.28487 N  /  50.28487N
  Degree-decimal minutes (DDM):   50°17.092N  /  50 17.092 N
  Degrees-minutes-seconds (DMS):  50°17'5.52"N  /  50 17 5.52 N

All output in DDM: DD°MM.mmmN, DDD°MM.mmmW
Discrepancy threshold: 100m
"""

import re
import math
import sys
import argparse

THRESHOLD_M = 100  # metres — flag discrepancy above this


# ---------------------------------------------------------------------------
# Parsing
# ---------------------------------------------------------------------------

def parse_coordinate(raw: str) -> tuple[float, str]:
    """
    Parse a coordinate string in DD, DDM, or DMS format.
    Returns (decimal_degrees, hemisphere) where hemisphere is N/S/E/W.
    Raises ValueError with a descriptive message if parsing fails.
    """
    raw = raw.strip()

    # Extract hemisphere letter
    hemi_match = re.search(r'[NSEWnsew]', raw)
    if not hemi_match:
        raise ValueError(f"Cannot determine hemisphere (N/S/E/W) in: '{raw}'")
    hemi = hemi_match.group().upper()

    # Remove hemisphere letter and clean up
    cleaned = re.sub(r'[NSEWnsew°\'"°]', ' ', raw).strip()
    parts = [p for p in re.split(r'[\s,]+', cleaned) if p]

    try:
        if len(parts) == 1:
            # Decimal degrees: 50.28487
            dd = float(parts[0])
        elif len(parts) == 2:
            # Degree-decimal minutes: 50 17.092
            dd = float(parts[0]) + float(parts[1]) / 60
        elif len(parts) == 3:
            # Degrees-minutes-seconds: 50 17 5.52
            dd = float(parts[0]) + float(parts[1]) / 60 + float(parts[2]) / 3600
        else:
            raise ValueError(f"Unexpected number of parts ({len(parts)}) in: '{raw}'")
    except ValueError as e:
        raise ValueError(f"Could not parse numeric values in '{raw}': {e}")

    if hemi in ('S', 'W'):
        dd = -dd

    return dd, hemi


def parse_position(raw: str) -> tuple[float, float]:
    """
    Parse a full position string containing both lat and lon.
    Accepts comma-separated pair or two space-separated coordinate strings.
    Returns (lat_dd, lon_dd) in decimal degrees.
    """
    raw = raw.strip()

    # Try splitting on comma first (most common: "50°17.092N, 003°58.119W")
    # But be careful — some DMS formats use commas too. Split on comma only if
    # we get exactly two parts each containing a hemisphere letter.
    parts = [p.strip() for p in raw.split(',')]
    if len(parts) == 2 and re.search(r'[NSns]', parts[0]) and re.search(r'[EWew]', parts[1]):
        lat_dd, _ = parse_coordinate(parts[0])
        lon_dd, _ = parse_coordinate(parts[1])
        return lat_dd, lon_dd

    # Otherwise try splitting into two hemisphered tokens
    tokens = re.split(r'\s+', raw)
    # Rebuild into lat and lon by finding hemisphere boundaries
    lat_parts, lon_parts = [], []
    in_lon = False
    for t in tokens:
        if re.search(r'[EWew]', t):
            in_lon = True
        if in_lon:
            lon_parts.append(t)
        else:
            lat_parts.append(t)

    if lat_parts and lon_parts:
        lat_dd, _ = parse_coordinate(' '.join(lat_parts))
        lon_dd, _ = parse_coordinate(' '.join(lon_parts))
        return lat_dd, lon_dd

    raise ValueError(f"Could not parse position from: '{raw}'")


# ---------------------------------------------------------------------------
# Conversion and formatting
# ---------------------------------------------------------------------------

def dd_to_ddm(dd: float, is_lon: bool = False) -> str:
    """Convert decimal degrees to DDM string."""
    hemi_pos = 'E' if is_lon else 'N'
    hemi_neg = 'W' if is_lon else 'S'
    hemi = hemi_pos if dd >= 0 else hemi_neg
    dd = abs(dd)
    degrees = int(dd)
    minutes = (dd - degrees) * 60
    width = 3 if is_lon else 2
    return f"{degrees:0{width}d}°{minutes:06.3f}{hemi}"


def format_position_ddm(lat_dd: float, lon_dd: float) -> str:
    return f"{dd_to_ddm(lat_dd, False)}, {dd_to_ddm(lon_dd, True)}"


def detect_input_format(raw: str) -> str:
    """Best-effort detection of input format for recording purposes."""
    cleaned = re.sub(r'[NSEWnsew°\'"°,]', ' ', raw).strip()
    parts = [p for p in re.split(r'[\s]+', cleaned) if p]
    coord_parts = len([p for p in parts if re.match(r'^\d+\.?\d*$', p)])
    if coord_parts <= 2:
        if any('.' in p for p in parts):
            return 'DD' if coord_parts == 1 else 'DDM'
        return 'DMS'
    return 'DMS'


# ---------------------------------------------------------------------------
# Distance calculation
# ---------------------------------------------------------------------------

def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance in metres between two points."""
    R = 6_371_000  # Earth radius in metres
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlam = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlam / 2) ** 2
    return R * 2 * math.asin(math.sqrt(a))


# ---------------------------------------------------------------------------
# Output helpers
# ---------------------------------------------------------------------------

def validation_line(distance_m: float, name1: str, name2: str) -> str:
    if distance_m <= THRESHOLD_M:
        return f"Consistent ✓  —  {distance_m:.0f}m apart (threshold: {THRESHOLD_M}m)"
    else:
        return (f"Discrepancy ⚠️  —  {distance_m:.0f}m apart (threshold: {THRESHOLD_M}m)\n"
                f"  Record both positions and investigate before committing to a canonical position.")


def database_snippet(name: str, coords_ddm: str, original_format: str, role: str) -> str:
    return f"| {name:<30} | {coords_ddm} | {original_format:<10} | {role} |"


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Coordinate conversion and validation for Plymouth dive site database.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__
    )
    parser.add_argument('coords', nargs='+',
                        help='One position (convert only) or two positions (compare)')
    parser.add_argument('--names', nargs='+', default=None,
                        help='Source names for each position (e.g. PSD Wrecksite)')
    args = parser.parse_args()

    # Reconstruct positions — handle the case where a "50°17.092N, 003°58.119W"
    # single position gets split by the shell on the comma
    raw_inputs = args.coords
    positions_raw = []
    i = 0
    while i < len(raw_inputs):
        token = raw_inputs[i]
        # If token contains N or S but not E or W, it's just the lat half — merge with next
        has_lat_hemi = bool(re.search(r'[NSns]', token))
        has_lon_hemi = bool(re.search(r'[EWew]', token))
        if has_lat_hemi and not has_lon_hemi and i + 1 < len(raw_inputs):
            positions_raw.append(token + ', ' + raw_inputs[i + 1])
            i += 2
        else:
            positions_raw.append(token)
            i += 1

    names = args.names or [f"Source {n+1}" for n in range(len(positions_raw))]

    if len(positions_raw) == 1:
        # Single position — convert and display
        raw = positions_raw[0]
        try:
            lat_dd, lon_dd = parse_position(raw)
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)

        ddm = format_position_ddm(lat_dd, lon_dd)
        fmt = detect_input_format(raw)

        print()
        print(f"  Input:   {raw}")
        print(f"  Format:  {fmt}")
        print(f"  DDM:     {ddm}")
        print()
        print("  Database entry row:")
        print(f"  | {names[0]:<30} | {ddm} | {fmt:<10} | Primary |")
        print()

    elif len(positions_raw) == 2:
        # Two positions — convert both and compare
        results = []
        for raw, name in zip(positions_raw, names):
            try:
                lat_dd, lon_dd = parse_position(raw)
            except ValueError as e:
                print(f"Error parsing '{name}' position: {e}", file=sys.stderr)
                sys.exit(1)
            ddm = format_position_ddm(lat_dd, lon_dd)
            fmt = detect_input_format(raw)
            results.append((name, raw, lat_dd, lon_dd, ddm, fmt))

        distance = haversine_m(results[0][2], results[0][3], results[1][2], results[1][3])
        verdict = validation_line(distance, results[0][0], results[1][0])

        print()
        for i, (name, raw, lat_dd, lon_dd, ddm, fmt) in enumerate(results):
            role = "Primary" if i == 0 else "Cross-check"
            print(f"  {name}")
            print(f"    Input:  {raw}")
            print(f"    Format: {fmt}")
            print(f"    DDM:    {ddm}")
            print()

        print(f"  Distance: {verdict}")
        print()
        print("  Database Coordinates block:")
        print()
        print(f"  | {'Source':<30} | {'Coordinates (DDM)':<26} | {'Orig. format':<12} | Role       |")
        print(f"  |{'-'*32}|{'-'*28}|{'-'*14}|{'-'*12}|")
        for i, (name, raw, lat_dd, lon_dd, ddm, fmt) in enumerate(results):
            role = "Primary" if i == 0 else "Cross-check"
            print(f"  | {name:<30} | {ddm:<26} | {fmt:<12} | {role:<10} |")
        print()
        canonical = results[0]
        print(f"  **Canonical position**: {canonical[4]} ({canonical[0]})")
        dist_str = f"{distance:.0f}m"
        if distance <= THRESHOLD_M:
            print(f"  **Cross-check distance**: {dist_str} — consistent ✓")
        else:
            print(f"  **Cross-check distance**: {dist_str} — discrepancy ⚠️")
        print()

    else:
        print("Error: provide one position (convert) or two positions (compare).", file=sys.stderr)
        sys.exit(1)


if __name__ == '__main__':
    main()
