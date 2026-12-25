from pathlib import Path
import csv
import json
import tempfile
import unittest
import struct
import zlib

from seismic_database import Database, DataError, DataUnavailableError


ROOT = Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT/'seismic_database/schema.json').read_text('utf-8'))


class ReaderTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.manifest = {'status':'test_fixture','expected_model_count':1,
                         'tables':{t:'pending' for t in SCHEMA['tables']}}
        self.write('models',[dict(model_id='TB0001',occupancy='office',height_m=3,storeys=1)])

    def write(self, table, rows):
        with (self.directory/(table+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
            w = csv.DictWriter(f,fieldnames=SCHEMA['tables'][table]['fields'])
            w.writeheader()
            w.writerows(rows)
        self.manifest['tables'][table] = 'published'
        (self.directory/'manifest.json').write_text(json.dumps(self.manifest),encoding='utf-8')

    def db(self):
        return Database(self.directory)

    def response(self, **updates):
        row = dict(model_id='TB0001',storey=1,case_id='CASE1',direction='X',quantity='idr',
                   acceleration_kind=None,unit='ratio',value=.002,
                   response_source='refined_finite_element',story_shear_before_adjustment_kn=None,
                   shear_weight_factor=None)
        return {**row,**updates}

    def spectra(self):
        self.write('spectra',[dict(spectrum_id='S1',period_s=0,sa_m_s2=1,damping_ratio=.05),
                              dict(spectrum_id='S1',period_s=2,sa_m_s2=3,damping_ratio=.05)])

    def full_fixture(self):
        self.write('building_properties',[dict(model_id='TB0001',structure_system='shear_wall',
            total_floor_area_m2=100,total_mass_t=200,mean_storey_height_m=3,
            fortification_intensity=7,design_acceleration_g=.1,basic_wind_pressure_kpa=.5)])
        self.write('floors',[dict(model_id='TB0001',storey=1,height_m=3,elevation_m=3,
                                 area_m2=100,mass_t=200)])
        self.write('modes',[dict(model_id='TB0001',case_id='CASE1',mode_role=role,mode_index=i+1,
            period_s=1,period_reduction_factor=.9,reference_spectrum_period_s=.9,
            response_period_reduction_factor=.9,response_spectrum_period_s=.9,associated_direction='X' if i%2 == 0 else 'Y',
            mass_participation_x=.3,mass_participation_y=.2,direction_angle_deg=0)
            for i,role in enumerate(SCHEMA['mode_roles'])])
        self.spectra()
        self.write('analysis_cases',[dict(model_id='TB0001',case_id='CASE1',spectrum_id='S1',
                                          level='medium_earthquake',damping_ratio=.05,spectrum_scale_factor=2)])
        responses = []
        for direction in ('X','Y'):
            for quantity,unit in SCHEMA['response_units'].items():
                responses.append(self.response(direction=direction,quantity=quantity,unit=unit,
                    acceleration_kind='equivalent_inertia' if quantity == 'acceleration' else None,
                    story_shear_before_adjustment_kn=.001 if quantity == 'story_shear' else None,
                    shear_weight_factor=2 if quantity == 'story_shear' else None))
        self.write('responses',responses)
        self.write('materials_floor',[dict(model_id='TB0001',storey=1,concrete_m3=30,
                                          reinforcement_kg=3000,structural_steel_kg=100,quantity_source='design_aggregate')])
        self.write('materials_building',[dict(model_id='TB0001',concrete_m3=30,reinforcement_kg=3000,
            structural_steel_kg=100,above_ground_area_m2=100,steel_composition_class='low',material_model_class='low',structural_steel_fraction=100/3100,
            yc_m3_m2=.3,yr_kg_m3=3100/30,ys_kg_m2=0)])
        def chunk(kind,payload):
            return struct.pack('>I',len(payload))+kind+payload+struct.pack('>I',zlib.crc32(kind+payload)&0xffffffff)
        png = (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1,1,8,2,0,0,0))
               +chunk(b'IDAT',zlib.compress(b'\x00\xff\xff\xff'))+chunk(b'IEND',b''))
        (self.directory/'TB0001.png').write_bytes(png)
        self.write('images',[dict(model_id='TB0001',relative_path='TB0001.png')])

    def test_real_catalog_has_exact_cohort_and_two_occupancies(self):
        db = Database(ROOT/'data')
        self.assertEqual(len(db.models()),602)
        self.assertEqual(len(db.models(occupancy='residential')),346)
        self.assertEqual(len(db.models(occupancy='office')),256)
        self.assertTrue(db.validate()['ok'])

    def test_declared_occupancy_counts_are_checked(self):
        self.manifest['occupancy_counts'] = {'residential':1}
        (self.directory/'manifest.json').write_text(json.dumps(self.manifest),encoding='utf-8')
        self.assertIn('models: occupancy counts differ from the manifest',self.db().validate()['errors'])

    def test_complete_release_rejects_catalog_only(self):
        self.assertFalse(Database(ROOT/'data').validate(release=True)['ok'])

    def test_pending_response_raises_instead_of_returning_zeros(self):
        with self.assertRaises(DataUnavailableError):
            self.db().responses('TB0001')

    def test_duplicate_model_is_rejected(self):
        row = self.db().models()[0]
        self.write('models',[row,row])
        with self.assertRaises(DataError):
            self.db().models()

    def test_unexpected_column_is_rejected(self):
        (self.directory/'models.csv').write_text('model_id,occupancy,height_m,storeys,phone\nTB0001,office,3,1,private\n')
        with self.assertRaises(DataError):
            self.db().read('models')

    def test_nonfinite_value_is_rejected(self):
        self.write('models',[dict(model_id='TB0001',occupancy='office',height_m='nan',storeys=1)])
        with self.assertRaises(DataError):
            self.db().models()

    def test_unknown_table_cannot_be_used_as_file_path(self):
        with self.assertRaises(DataError):
            self.db().read('../private')

    def test_unknown_model_and_non_xy_direction_are_rejected(self):
        with self.assertRaises(DataError):
            self.db().responses('missing')
        with self.assertRaises(DataError):
            self.db().responses('TB0001',direction='T1')

    def test_stored_response_is_not_rescaled_on_read(self):
        self.write('responses',[self.response()])
        self.assertAlmostEqual(self.db().responses('TB0001')[0]['value'],.002)

    def test_shear_design_factor_is_not_applied_again_on_read(self):
        self.write('responses',[self.response(quantity='story_shear',unit='kN',
            story_shear_before_adjustment_kn=.001,shear_weight_factor=2)])
        self.assertAlmostEqual(self.db().responses('TB0001')[0]['value'],.002)
        self.assertTrue(self.db().validate()['ok'])

    def test_inconsistent_shear_design_factor_is_rejected(self):
        self.write('responses',[self.response(quantity='story_shear',unit='kN',
            story_shear_before_adjustment_kn=.001,shear_weight_factor=3)])
        self.assertIn('responses: storey shear and design factor are inconsistent',self.db().validate()['errors'])

    def test_shear_fields_on_drift_are_rejected(self):
        self.write('responses',[self.response(shear_weight_factor=2)])
        self.assertIn('responses: shear fields require story_shear',self.db().validate()['errors'])

    def test_acceleration_definition_is_required(self):
        self.write('responses',[self.response(quantity='acceleration',unit='m/s2')])
        self.assertIn('responses: acceleration definition is required',self.db().validate()['errors'])

    def test_response_source_is_checked_before_returning_data(self):
        self.write('responses',[self.response(response_source='unsupported_source')])
        with self.assertRaisesRegex(DataError,'response_source must be refined_finite_element'):
            self.db().responses('TB0001')

    def test_unrecognized_response_columns_are_not_accepted(self):
        self.write('responses',[self.response()])
        path = self.directory/'responses.csv'
        with path.open(encoding='utf-8-sig') as handle:
            rows = list(csv.reader(handle))
        rows[0].append('unrecognized_field')
        rows[1].append('1.05')
        with path.open('w',newline='') as f:
            csv.writer(f).writerows(rows)
        with self.assertRaises(DataError):
            self.db().responses('TB0001')

    def test_spectrum_interpolation_and_no_extrapolation(self):
        self.spectra()
        db = self.db()
        self.assertAlmostEqual(db.spectral_acceleration('S1',1),2)
        self.assertAlmostEqual(db.spectral_acceleration('S1',2),3)
        with self.assertRaises(DataError):
            db.spectral_acceleration('S1',3)

    def test_fully_populated_consistent_fixture_passes(self):
        self.full_fixture()
        self.assertEqual(self.db().validate(release=True)['errors'],[])

    def test_intensity_outside_dataset_range_is_rejected(self):
        self.full_fixture()
        self.manifest['seismic_design_intensities'] = [6,7,8]
        rows = self.db().read('building_properties')
        rows[0]['fortification_intensity'] = 9
        rows[0]['design_acceleration_g'] = .4
        self.write('building_properties',rows)
        self.assertIn('building_properties: intensity is outside the dataset range',self.db().validate()['errors'])

    def test_reference_period_reduction_factor_one_blocks_release(self):
        self.full_fixture()
        rows = self.db().read('modes')
        rows[0]['period_reduction_factor'] = 1
        rows[0]['reference_spectrum_period_s'] = rows[0]['period_s']
        self.write('modes',rows)
        self.assertFalse(self.db().validate(release=True)['ok'])

    def test_response_period_reduction_factor_one_is_valid(self):
        self.full_fixture()
        modes = self.db().read('modes')
        for mode in modes:
            mode['response_period_reduction_factor'] = 1
            mode['response_spectrum_period_s'] = mode['period_s']
        self.write('modes',modes)
        db = self.db()
        self.assertEqual(db.validate(release=True)['errors'],[])
        self.assertAlmostEqual(db.read('modes')[0]['reference_spectrum_period_s'],.9)
        self.assertAlmostEqual(db.response_spectrum_period('TB0001','CASE1','translation_1'),1.)

    def test_case_factor_point_99_is_preserved(self):
        self.full_fixture()
        modes = self.db().read('modes')
        for mode in modes:
            mode['response_period_reduction_factor'] = .99
            mode['response_spectrum_period_s'] = mode['period_s']*.99
        self.write('modes',modes)
        db = self.db()
        self.assertTrue(db.validate(release=True)['ok'])
        self.assertAlmostEqual(db.response_spectrum_period('TB0001','CASE1','translation_1'),.99)

    def test_invalid_response_period_reduction_factor_is_rejected(self):
        self.full_fixture()
        for factor in (0,-.1,1.01):
            with self.subTest(factor=factor):
                modes = self.db().read('modes')
                modes[0]['response_period_reduction_factor'] = factor
                self.write('modes',modes)
                db = self.db()
                self.assertIn('modes: response period reduction factor must be in (0,1]',db.validate()['errors'])
                with self.assertRaises(DataError):
                    db.response_spectrum_period('TB0001','CASE1','translation_1')

    def test_period_reduction_factors_have_explicit_numerators_and_denominator(self):
        self.full_fixture()
        modes = self.db().read('modes')
        mode = modes[0]
        mode.update(period_s=2,reference_spectrum_period_s=1.8,
                    response_period_reduction_factor=1,response_spectrum_period_s=2)
        self.write('modes',modes)
        db = self.db()
        self.assertTrue(db.validate(release=True)['ok'])
        self.assertAlmostEqual(mode['reference_spectrum_period_s']/mode['period_s'],mode['period_reduction_factor'])
        self.assertAlmostEqual(mode['response_spectrum_period_s']/mode['period_s'],mode['response_period_reduction_factor'])
        self.assertAlmostEqual(db.response_spectrum_period('TB0001','CASE1',mode['mode_role']),2)

    def test_same_modal_role_can_have_distinct_case_period_reduction_factors(self):
        self.full_fixture()
        cases = self.db().read('analysis_cases')
        cases.append({**cases[0],'case_id':'CASE2'})
        self.write('analysis_cases',cases)
        modes = self.db().read('modes')
        modes += [{**r,'case_id':'CASE2','response_period_reduction_factor':1,
                   'response_spectrum_period_s':r['period_s']} for r in modes]
        self.write('modes',modes)
        responses = self.db().read('responses')
        self.write('responses',responses+[{**r,'case_id':'CASE2'} for r in responses])
        db = self.db()
        self.assertTrue(db.validate(release=True)['ok'])
        self.assertAlmostEqual(db.response_spectrum_period('TB0001','CASE1','translation_1'),.9)
        self.assertAlmostEqual(db.response_spectrum_period('TB0001','CASE2','translation_1'),1)

    def test_complete_modal_coverage_is_required_per_case(self):
        self.full_fixture()
        cases = self.db().read('analysis_cases')
        self.write('analysis_cases',cases+[{**cases[0],'case_id':'CASE2'}])
        modes = self.db().read('modes')
        self.write('modes',modes+[{**r,'case_id':'CASE2'} for r in modes if r['mode_role']!='torsion_1'])
        self.assertIn('modes: each model and case needs exactly the five specified roles',self.db().validate(release=True)['errors'])

    def test_inconsistent_response_spectrum_period_is_rejected(self):
        self.full_fixture()
        modes = self.db().read('modes')
        modes[0]['response_spectrum_period_s'] = .5
        self.write('modes',modes)
        self.assertIn('modes: response spectrum period and period reduction factor are inconsistent',self.db().validate()['errors'])
        with self.assertRaises(DataError):
            self.db().response_spectrum_period('TB0001','CASE1','translation_1')

    def test_response_reader_retains_the_roof_and_all_other_storeys(self):
        self.write('models',[dict(model_id='TB0001',occupancy='office',height_m=30,storeys=10)])
        self.write('responses',[self.response(storey=i,value=i*.0001) for i in range(1,11)])
        rows = self.db().responses('TB0001',quantity='idr',direction='X')
        self.assertEqual({r['storey'] for r in rows},set(range(1,11)))
        self.assertAlmostEqual(next(r['value'] for r in rows if r['storey']==10),.001)

    def test_unknown_demand_level_is_rejected(self):
        self.full_fixture()
        rows = self.db().read('analysis_cases')
        rows[0]['level'] = 'unknown_level'
        self.write('analysis_cases',rows)
        self.assertIn('analysis_cases: unknown demand-level label',self.db().validate()['errors'])

    def test_nonpositive_spectrum_scale_is_rejected(self):
        self.full_fixture()
        rows = self.db().read('analysis_cases')
        rows[0]['spectrum_scale_factor'] = 0
        self.write('analysis_cases',rows)
        self.assertIn('analysis_cases: spectrum scale factor must be positive',self.db().validate()['errors'])

    def test_material_floor_totals_are_reconciled(self):
        self.full_fixture()
        rows = self.db().read('materials_floor')
        rows[0]['concrete_m3'] = 29
        self.write('materials_floor',rows)
        self.assertIn('materials_building: floor sum differs from building total',self.db().validate()['errors'])

    def test_low_steel_class_preserves_steel_and_uses_paper_denominators(self):
        self.full_fixture()
        row = self.db().read('materials_building')[0]
        self.assertEqual(row['structural_steel_kg'],100)
        self.assertAlmostEqual(row['yr_kg_m3'],3100/30)
        self.assertEqual(row['ys_kg_m2'],0)
        self.assertTrue(self.db().validate()['ok'])

    def test_material_model_class_and_current_mass_fraction_are_independent(self):
        self.full_fixture()
        rows = self.db().read('materials_building')
        rows[0].update(material_model_class='intermediate',yr_kg_m3=3000/30,ys_kg_m2=100/100)
        self.write('materials_building',rows)
        self.assertEqual(rows[0]['steel_composition_class'],'low')
        self.assertTrue(self.db().validate()['ok'])

    def test_inconsistent_structural_steel_fraction_is_rejected(self):
        self.full_fixture()
        rows = self.db().read('materials_building')
        rows[0]['structural_steel_fraction'] = .2
        self.write('materials_building',rows)
        self.assertIn('materials_building: inconsistent structural steel fraction',self.db().validate()['errors'])

    def test_unknown_material_model_class_is_rejected(self):
        self.full_fixture()
        rows = self.db().read('materials_building')
        rows[0]['material_model_class'] = 'unknown'
        self.write('materials_building',rows)
        self.assertIn('materials_building: unknown material model class',self.db().validate()['errors'])

    def test_modal_mass_percentage_is_not_accepted_as_fraction(self):
        self.full_fixture()
        rows = self.db().read('modes')
        rows[0]['mass_participation_x'] = 68.06
        self.write('modes',rows)
        self.assertIn('modes: mass participation must be a fraction',self.db().validate()['errors'])

    def test_missing_value_is_distinct_from_a_numerical_zero(self):
        self.write('responses',[self.response(value=None)])
        row = self.db().read('responses')[0]
        self.assertIsNone(row['value'])
        self.assertTrue(self.db().validate()['ok'])

    def test_image_path_cannot_escape_data_directory(self):
        self.write('images',[dict(model_id='TB0001',relative_path='../TB0001.png')])
        self.assertIn('images: use a confined anonymous model_id.png path',self.db().validate()['errors'])

    def test_truncated_image_is_rejected(self):
        self.full_fixture()
        (self.directory/'TB0001.png').write_bytes(b'\x89PNG\r\n\x1a\n')
        self.assertIn('images: incomplete PNG or invalid chunk CRC',self.db().validate()['errors'])

    def test_illustration_subset_has_complete_original_xy_profiles(self):
        models = {m['model_id']:m for m in Database(ROOT/'data').models()}
        with (ROOT/'examples/data/drift_profiles.csv').open(encoding='utf-8') as handle:
            rows = list(csv.DictReader(handle))
        with (ROOT/'examples/data/analysis_cases.csv').open(encoding='utf-8') as handle:
            cases = list(csv.DictReader(handle))
        self.assertEqual(len(rows),620)
        self.assertEqual(len(cases),8)
        keys = {(r['model_id'],r['storey'],r['case_id'],r['direction']) for r in rows}
        self.assertEqual(len(keys),len(rows))
        case_keys = {(c['model_id'],c['case_id']) for c in cases}
        for row in rows:
            self.assertEqual(row['response_source'],'refined_finite_element')
            self.assertIn((row['model_id'],row['case_id']),case_keys)
            self.assertGreaterEqual(float(row['idr']),0)
        for mid,case_id in case_keys:
            self.assertIn(mid,models)
            profile = [r for r in rows if r['model_id'] == mid and r['case_id'] == case_id]
            expected = {(str(i),d) for i in range(1,models[mid]['storeys']+1) for d in ('X','Y')}
            self.assertEqual({(r['storey'],r['direction']) for r in profile},expected)
            self.assertAlmostEqual(max(float(r['elevation_m']) for r in profile),models[mid]['height_m'],places=4)

    def test_illustration_modes_match_response_cases_and_period_definitions(self):
        with (ROOT/'examples/data/modes.csv').open(encoding='utf-8') as handle:
            modes = list(csv.DictReader(handle))
        with (ROOT/'examples/data/analysis_cases.csv').open(encoding='utf-8') as handle:
            cases = list(csv.DictReader(handle))
        self.assertEqual(len(modes),8)
        self.assertEqual({(m['model_id'],m['case_id']) for m in modes},
                         {(c['model_id'],c['case_id']) for c in cases})
        for mode in modes:
            self.assertEqual(mode['mode_role'],'translation_1')
            self.assertGreater(int(mode['mode_index']),0)
            self.assertGreater(float(mode['period_s']),0)
            for numerator,factor in (
                    ('reference_spectrum_period_s','period_reduction_factor'),
                    ('response_spectrum_period_s','response_period_reduction_factor')):
                self.assertAlmostEqual(float(mode[numerator])/float(mode['period_s']),float(mode[factor]))
            for field in ('mass_participation_x','mass_participation_y'):
                self.assertGreaterEqual(float(mode[field]),0)
                self.assertLessEqual(float(mode[field]),1)
            self.assertIn(mode['associated_direction'],('X','Y'))
            self.assertGreaterEqual(float(mode['direction_angle_deg']),0)
            self.assertLess(float(mode['direction_angle_deg']),360)


if __name__ == '__main__':
    unittest.main()
