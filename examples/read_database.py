"""Run: python examples/read_database.py, from the repository root."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from seismic_database import Database, DataUnavailableError

db = Database(Path(__file__).resolve().parents[1]/'data')
print('Buildings:', len(db.models()))
print('Office:',len(db.models(occupancy='office')))
first = db.models()[0]['model_id']
try:
    for row in db.responses(first, quantity='idr', direction='X'):
        print(row['storey'], row['value_raw'], row['value_published'])
except DataUnavailableError as exc:
    print('Response release status:',exc)
