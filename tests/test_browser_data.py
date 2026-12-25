import json
from pathlib import Path
import unittest
from seismic_database import Database

ROOT = Path(__file__).resolve().parents[1]


class BrowserDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = Database(ROOT/'data')
        cls.materials = {r['model_id']:r for r in cls.db.read('materials_building')}
        cls.responses = {(r['model_id'],r['storey'],r['direction'],r['quantity']):r['value']
                         for r in cls.db.read('responses')}
        cls.spectra = {}
        for r in cls.db.read('spectra'):
            cls.spectra.setdefault(r['spectrum_id'],[]).append([r['period_s'],r['sa_m_s2']])

    def test_all_browser_models_match_published_csv_records(self):
        catalog = json.loads((ROOT/'web/data/catalog.json').read_text('utf8'))
        self.assertEqual({r['model_id'] for r in catalog['models']},set(self.materials))
        self.assertEqual(len(catalog['models']),602)
        for entry in catalog['models']:
            mid = entry['model_id']
            bundle = json.loads((ROOT/'web/data/models'/(mid+'.json')).read_text('utf8'))
            self.assertEqual(bundle['materials'],self.materials[mid])
            self.assertEqual(bundle['spectrum'],self.spectra[bundle['analysis_case']['spectrum_id']])
            self.assertEqual(len(bundle['materials_floor']),entry['storeys'])
            self.assertEqual(len(bundle['modes']),5)
            self.assertEqual({r['storey'] for r in bundle['responses']},set(range(1,entry['storeys']+1)))
            for r in bundle['responses']:
                for direction in ('X','Y'):
                    for quantity in ('idr','acceleration'):
                        self.assertEqual(r[quantity+'_'+direction.lower()],
                                         self.responses[mid,r['storey'],direction,quantity])
            self.assertTrue((ROOT/'data/images'/(mid+'.png')).is_file())

    def test_residential_material_model_uses_combined_steel_mass(self):
        residential = {m['model_id'] for m in self.db.models(occupancy='residential')}
        for mid in residential:
            r = self.materials[mid]
            self.assertEqual(r['material_model_class'],'low')
            self.assertAlmostEqual(r['yr_kg_m3'],(r['reinforcement_kg']+r['structural_steel_kg'])/r['concrete_m3'])
            self.assertEqual(r['ys_kg_m2'],0)


if __name__=='__main__':unittest.main()
