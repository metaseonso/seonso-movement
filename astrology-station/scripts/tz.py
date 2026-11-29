"""Historical UTC offset for a birth: python tz.py Europe/Lisbon "1990-06-14 08:15"  ->  offset 1, abbreviation WEST.
Always use this (or an equivalent zoneinfo lookup) rather than today's offset: daylight saving and war time rules changed."""
import sys
from datetime import datetime
from zoneinfo import ZoneInfo
zone, stamp = sys.argv[1], sys.argv[2]
dt = datetime.strptime(stamp, "%Y-%m-%d %H:%M").replace(tzinfo=ZoneInfo(zone))
off = dt.utcoffset().total_seconds() / 3600
print(f"--utc {off:g} --tz {dt.tzname()}   ({zone}, {stamp}, DST {'on' if dt.dst() else 'off'})")
