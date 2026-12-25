"""Read building and storey material quantities in their declared units."""
from pathlib import Path
from seismic_database import Database

db = Database(Path(__file__).resolve().parents[1] / 'data')
model_id = 'TB0527'
whole = next(r for r in db.read('materials_building') if r['model_id'] == model_id)
floors = [r for r in db.read('materials_floor') if r['model_id'] == model_id]
print(model_id, 'storeys:', len(floors))
for field, unit in [('concrete_m3', 'm³'), ('reinforcement_kg', 'kg'), ('structural_steel_kg', 'kg')]:
    print(field, whole[field], unit, 'storey sum:', sum(r[field] for r in floors))
print('Material model class:', whole['material_model_class'])
print('Structural steel mass fraction:', whole['structural_steel_fraction'])
