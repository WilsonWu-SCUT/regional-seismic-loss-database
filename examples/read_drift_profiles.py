"""Read the published illustration subset using only the standard library."""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_profiles():
    with (ROOT/'examples/data/drift_profiles.csv').open(encoding='utf-8', newline='') as handle:
        rows = list(csv.DictReader(handle))
    result = []
    for row in rows:
        if row['response_source'] != 'refined_finite_element':
            raise ValueError('Only refined finite-element responses are supported')
        if row['direction'] not in ('X', 'Y'):
            raise ValueError('Direction must be X or Y')
        result.append({**row, 'storey': int(row['storey']),
                       'elevation_m': float(row['elevation_m']), 'idr': float(row['idr'])})
    return result


if __name__ == '__main__':
    profiles = load_profiles()
    print('Storey-direction records:', len(profiles))
    print('Records per building:', dict(Counter(row['model_id'] for row in profiles)))
    print('First record:', profiles[0])
