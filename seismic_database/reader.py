from __future__ import annotations

import bisect
import csv
import json
import math
import struct
import zlib
from collections import Counter, defaultdict
from pathlib import Path


class DataError(ValueError):
    """A supplied table is inconsistent with its declared schema."""


class DataUnavailableError(FileNotFoundError):
    """The requested research data have not been supplied."""


def _png_structure_is_valid(path):
    """Check complete PNG chunks and CRCs; this is not a pixel-rendering check."""
    raw = path.read_bytes()
    if not raw.startswith(b'\x89PNG\r\n\x1a\n'):
        return False
    offset, first, image_data = 8, True, False
    while offset+12 <= len(raw):
        size = struct.unpack('>I',raw[offset:offset+4])[0]
        kind = raw[offset+4:offset+8]
        end = offset+12+size
        if end > len(raw):
            return False
        payload = raw[offset+8:offset+8+size]
        crc = struct.unpack('>I',raw[offset+8+size:end])[0]
        if zlib.crc32(kind+payload)&0xffffffff != crc:
            return False
        if first:
            if kind != b'IHDR' or size != 13:
                return False
            width,height = struct.unpack('>II',payload[:8])
            if width == 0 or height == 0:
                return False
            first = False
        if kind == b'IDAT' and size:
            image_data = True
        if kind == b'IEND':
            return size == 0 and image_data and end == len(raw)
        offset = end
    return False


class Database:
    """Read a data directory. Numerical values are never adjusted on access."""

    def __init__(self, directory):
        self.directory = Path(directory).resolve()
        self.schema = json.loads(Path(__file__).with_name('schema.json').read_text('utf-8'))
        try:
            self.manifest = json.loads((self.directory/'manifest.json').read_text('utf-8-sig'))
        except FileNotFoundError as exc:
            raise DataUnavailableError('manifest.json is missing') from exc
        self._cache = {}

    def read(self, table):
        """Return typed records; unknown, absent, or malformed tables raise."""
        if table not in self.schema['tables']:
            raise DataError(f'Unknown table: {table}')
        if table not in self._cache:
            spec = self.schema['tables'][table]
            path = self.directory/spec['file']
            if not path.is_file():
                raise DataUnavailableError(f'{table} is pending; supply {spec["file"]}')
            with path.open(encoding='utf-8-sig', newline='') as handle:
                reader = csv.DictReader(handle)
                fields = reader.fieldnames or []
                if len(fields) != len(set(fields)) or set(fields) != set(spec['fields']):
                    raise DataError(f'{table}: columns must match the published schema exactly')
                result = []
                seen = set()
                for number, row in enumerate(reader, 2):
                    if None in row or any(v is None for v in row.values()):
                        raise DataError(f'{table}:{number}: wrong number of CSV cells')
                    typed = {}
                    for name, kind in spec['fields'].items():
                        value = row[name].strip()
                        optional = kind.endswith('?')
                        kind = kind.rstrip('?')
                        if not value:
                            if optional:
                                typed[name] = None
                                continue
                            raise DataError(f'{table}:{number}: {name} is required')
                        try:
                            if kind == 'float':
                                parsed = float(value)
                                if not math.isfinite(parsed):
                                    raise ValueError('nonfinite number')
                            elif kind == 'int':
                                parsed = int(value)
                            elif kind == 'bool':
                                if value.lower() not in ('true', 'false', '0', '1'):
                                    raise ValueError('invalid boolean')
                                parsed = value.lower() in ('true', '1')
                            else:
                                parsed = value
                        except ValueError as exc:
                            raise DataError(f'{table}:{number}: invalid {name}') from exc
                        typed[name] = parsed
                    if table == 'responses' and typed['response_source'] != self.schema['response_source']:
                        raise DataError(f'{table}:{number}: response_source must be refined_finite_element')
                    key = tuple(typed[k] for k in spec['key'])
                    if key in seen:
                        raise DataError(f'{table}:{number}: duplicate key')
                    seen.add(key)
                    result.append(typed)
            self._cache[table] = result
        return [row.copy() for row in self._cache[table]]

    def models(self, *, occupancy=None):
        if occupancy not in (None, 'residential', 'office'):
            raise DataError('occupancy must be residential or office')
        return [r for r in self.read('models') if occupancy is None or r['occupancy'] == occupancy]

    def _check_model(self, model_id):
        if model_id not in {m['model_id'] for m in self.models()}:
            raise DataError(f'Unknown anonymous model: {model_id}')

    def floors(self, model_id):
        self._check_model(model_id)
        return sorted((r for r in self.read('floors') if r['model_id'] == model_id), key=lambda r:r['storey'])

    def responses(self, model_id, *, quantity=None, direction=None, case_id=None):
        self._check_model(model_id)
        if direction not in (None, 'X', 'Y'):
            raise DataError('direction must be X or Y')
        if quantity not in (None, *self.schema['response_units']):
            raise DataError('Unknown response quantity')
        return [r for r in self.read('responses') if r['model_id'] == model_id
                and (quantity is None or r['quantity'] == quantity)
                and (direction is None or r['direction'] == direction)
                and (case_id is None or r['case_id'] == case_id)]

    def response_spectrum_period(self, model_id, case_id, mode_role):
        """Return the mode's spectrum period for the specified analysis case."""
        self._check_model(model_id)
        if mode_role not in self.schema['mode_roles']:
            raise DataError('Unknown modal role')
        cases = [r for r in self.read('analysis_cases')
                 if r['model_id'] == model_id and r['case_id'] == case_id]
        if not cases:
            raise DataError('Unknown analysis case for this model')
        modes = [r for r in self.read('modes')
                 if r['model_id'] == model_id and r['case_id'] == case_id and r['mode_role'] == mode_role]
        if not modes:
            raise DataUnavailableError('Modal properties are unavailable for this model and case')
        mode = modes[0]
        factor = mode['response_period_reduction_factor']
        if not 0 < factor <= 1:
            raise DataError('Response period reduction factor must be in (0,1]')
        if mode['period_s'] <= 0 or mode['response_spectrum_period_s'] <= 0:
            raise DataError('Modal periods must be positive')
        if not math.isclose(mode['response_spectrum_period_s'],mode['period_s']*factor,rel_tol=1e-6,abs_tol=1e-9):
            raise DataError('Response spectrum period and period reduction factor are inconsistent')
        return mode['response_spectrum_period_s']

    def spectral_acceleration(self, spectrum_id, period_s):
        """Linearly interpolate supplied ordinates in m/s²; do not extrapolate."""
        if not math.isfinite(period_s) or period_s < 0:
            raise DataError('period_s must be finite and nonnegative')
        points = sorted((r for r in self.read('spectra') if r['spectrum_id'] == spectrum_id),
                        key=lambda r:r['period_s'])
        if len(points) < 2:
            raise DataUnavailableError('Spectrum needs at least two supplied ordinates')
        periods = [p['period_s'] for p in points]
        if period_s < periods[0] or period_s > periods[-1]:
            raise DataError('Requested period is outside the supplied spectrum')
        i = bisect.bisect_left(periods, period_s)
        if periods[i] == period_s:
            return points[i]['sa_m_s2']
        left, right = points[i-1], points[i]
        ratio = (period_s-left['period_s'])/(right['period_s']-left['period_s'])
        return left['sa_m_s2'] + ratio*(right['sa_m_s2']-left['sa_m_s2'])

    def validate(self, *, release=False):
        """Validate available data; release=True requires a full declared release."""
        errors, warnings, tables = [], [], {}
        availability = self.manifest.get('tables', {})
        for table, spec in self.schema['tables'].items():
            published = availability.get(table) == 'published'
            if not (self.directory/spec['file']).is_file():
                message = f'{table}: data are pending'
                (errors if published or release or table == 'models' else warnings).append(message)
                continue
            try:
                tables[table] = self.read(table)
            except DataError as exc:
                errors.append(str(exc))
                continue
            if release and not published:
                errors.append(f'{table}: not declared published')
        models = {r['model_id']:r for r in tables.get('models', [])}
        expected = self.manifest.get('expected_model_count')
        if len(models) != expected:
            errors.append(f'models: expected {expected}, found {len(models)}')
        declared_occupancy = self.manifest.get('occupancy_counts')
        if declared_occupancy is not None and dict(Counter(m['occupancy'] for m in models.values())) != declared_occupancy:
            errors.append('models: occupancy counts differ from the manifest')
        for m in models.values():
            if m['occupancy'] not in ('residential', 'office'):
                errors.append('models: invalid occupancy')
            if m['height_m'] <= 0 or m['storeys'] <= 0:
                errors.append('models: height and storeys must be positive')
        for name, rows in tables.items():
            if name == 'models':
                continue
            for r in rows:
                if 'model_id' in r and r['model_id'] not in models:
                    errors.append(f'{name}: unknown model_id')
                elif 'storey' in r and not 1 <= r['storey'] <= models[r['model_id']]['storeys']:
                    errors.append(f'{name}: storey outside model range')

        properties = {r['model_id']:r for r in tables.get('building_properties', [])}
        for r in properties.values():
            allowed_intensities = self.manifest.get('seismic_design_intensities', (6,7,8,9))
            if r['fortification_intensity'] not in allowed_intensities:
                errors.append('building_properties: intensity is outside the dataset range')
            if any(r[k] is not None and r[k] <= 0 for k in ('total_floor_area_m2', 'total_mass_t', 'mean_storey_height_m', 'basic_wind_pressure_kpa')):
                errors.append('building_properties: nonpositive area, mass, height or wind pressure')
            accelerations = {6:(.05,), 7:(.10,.15), 8:(.20,.30), 9:(.40,)}
            if not any(math.isclose(r['design_acceleration_g'], v, abs_tol=1e-8)
                       for v in accelerations.get(r['fortification_intensity'], ())):
                errors.append('building_properties: intensity and design acceleration are inconsistent')

        floor_rows = tables.get('floors', [])
        floor_keys = {(r['model_id'], r['storey']) for r in floor_rows}
        for r in floor_rows:
            if any(r[k] is not None and r[k] <= 0 for k in ('height_m', 'elevation_m', 'area_m2', 'mass_t')):
                errors.append('floors: nonpositive geometry or mass')
        for name in ('responses', 'materials_floor'):
            if 'floors' in tables:
                for r in tables.get(name, []):
                    if (r['model_id'], r['storey']) not in floor_keys:
                        errors.append(f'{name}: storey is missing from floors')
        for mid, model in models.items():
            rows = sorted((r for r in floor_rows if r['model_id'] == mid), key=lambda r:r['storey'])
            if release and len(rows) != model['storeys']:
                errors.append('floors: incomplete model coverage')
            if rows and all(r['height_m'] is not None and r['elevation_m'] is not None for r in rows):
                total = 0.
                for r in rows:
                    total += r['height_m']
                    if not math.isclose(total, r['elevation_m'], rel_tol=1e-5, abs_tol=1e-5):
                        errors.append('floors: heights and elevations disagree')
                if len(rows) == model['storeys'] and not math.isclose(total, model['height_m'], rel_tol=1e-4, abs_tol=.001):
                    errors.append('floors: total height differs from model height')

        cases = {(r['model_id'],r['case_id']):r for r in tables.get('analysis_cases', [])}
        roles = set(self.schema['mode_roles'])
        modal_roles = defaultdict(set)
        for r in tables.get('modes', []):
            modal_roles[(r['model_id'],r['case_id'])].add(r['mode_role'])
            if r['mode_role'] not in roles or r['period_s'] <= 0:
                errors.append('modes: invalid modal role or period')
            if r['associated_direction'] not in (None, 'X', 'Y'):
                errors.append('modes: invalid original global direction')
            if any(r[k] is not None and not 0 <= r[k] <= 1 for k in ('mass_participation_x','mass_participation_y')):
                errors.append('modes: mass participation must be a fraction')
            if r['direction_angle_deg'] is not None and not 0 <= r['direction_angle_deg'] < 360:
                errors.append('modes: invalid direction angle')
            if 'analysis_cases' in tables and (r['model_id'],r['case_id']) not in cases:
                errors.append('modes: unknown analysis case')
            if not 0 < r['period_reduction_factor'] < 1:
                errors.append('modes: reference period reduction factor must be in (0,1)')
            if not 0 < r['response_period_reduction_factor'] <= 1:
                errors.append('modes: response period reduction factor must be in (0,1]')
            for period, factor, label in (
                    ('reference_spectrum_period_s','period_reduction_factor','reference'),
                    ('response_spectrum_period_s','response_period_reduction_factor','response')):
                if r[period] <= 0:
                    errors.append('modes: spectrum periods must be positive')
                if not math.isclose(r[period],r['period_s']*r[factor],rel_tol=1e-6,abs_tol=1e-9):
                    errors.append(f'modes: {label} spectrum period and period reduction factor are inconsistent')
        if release:
            for key in cases:
                if modal_roles[key] != roles:
                    errors.append('modes: each model and case needs exactly the five specified roles')

        spectra = defaultdict(list)
        for r in tables.get('spectra', []):
            spectra[r['spectrum_id']].append(r)
            if r['period_s'] < 0 or r['sa_m_s2'] < 0 or not 0 < r['damping_ratio'] < 1:
                errors.append('spectra: invalid ordinate or damping')
        for c in cases.values():
            points = spectra.get(c['spectrum_id'], [])
            if len(points) < 2:
                errors.append('analysis_cases: missing spectrum ordinates')
            if any(not math.isclose(p['damping_ratio'], c['damping_ratio'], abs_tol=1e-9) for p in points):
                errors.append('analysis_cases: spectrum damping differs from case damping')
            if not 0 < c['damping_ratio'] < 1:
                errors.append('analysis_cases: invalid damping')
            if c['level'] not in ('frequent_earthquake','design_basis','medium_earthquake','maximum_considered','specified_spectrum'):
                errors.append('analysis_cases: unknown demand-level label')
            if c['spectrum_scale_factor'] <= 0:
                errors.append('analysis_cases: spectrum scale factor must be positive')

        response_keys = set()
        for r in tables.get('responses', []):
            response_keys.add((r['model_id'],r['storey'],r['case_id'],r['direction'],r['quantity']))
            if r['direction'] not in ('X','Y') or self.schema['response_units'].get(r['quantity']) != r['unit']:
                errors.append('responses: invalid direction, quantity, or unit')
            if r['quantity'] == 'acceleration' and r['acceleration_kind'] not in ('equivalent_inertia','absolute_pfa'):
                errors.append('responses: acceleration definition is required')
            if r['quantity'] != 'acceleration' and r['acceleration_kind'] is not None:
                errors.append('responses: acceleration definition on another response quantity')
            if 'analysis_cases' in tables and (r['model_id'],r['case_id']) not in cases:
                errors.append('responses: unknown analysis case')
            if r['value'] is not None and r['value'] < 0:
                errors.append('responses: peak magnitude cannot be negative')
            before = r['story_shear_before_adjustment_kn']
            factor = r['shear_weight_factor']
            if r['quantity'] != 'story_shear':
                if before is not None or factor is not None:
                    errors.append('responses: shear fields require story_shear')
            else:
                if before is not None and before < 0:
                    errors.append('responses: storey shear cannot be negative')
                if factor is not None and factor <= 0:
                    errors.append('responses: shear-weight factor must be positive')
                if all(v is not None for v in (before,factor,r['value'])) and not math.isclose(
                        before*factor,r['value'],rel_tol=1e-6,abs_tol=1e-10):
                    errors.append('responses: storey shear and design factor are inconsistent')
                if release and r['value'] is not None and (before is None or factor is None):
                    errors.append('responses: storey shear requires its design factor and pre-adjustment value')

        floor_materials = defaultdict(lambda:[0.,0.,0.])
        material_fields = ('concrete_m3','reinforcement_kg','structural_steel_kg')
        for r in tables.get('materials_floor', []):
            if r['quantity_source'] not in ('design_aggregate','estimated'):
                errors.append('materials_floor: unknown quantity source')
            for i,k in enumerate(material_fields):
                if r[k] is None:
                    if release:
                        errors.append('materials_floor: missing material quantity')
                elif r[k] < 0:
                    errors.append('materials_floor: negative material quantity')
                else:
                    floor_materials[r['model_id']][i] += r[k]
        for r in tables.get('materials_building', []):
            if any(r[k] is None or r[k] < 0 for k in material_fields) or r['above_ground_area_m2'] <= 0:
                errors.append('materials_building: invalid material total or area')
                continue
            if 'materials_floor' in tables:
                for i,k in enumerate(material_fields):
                    if not math.isclose(r[k],floor_materials[r['model_id']][i],rel_tol=1e-5,abs_tol=1e-6):
                        errors.append('materials_building: floor sum differs from building total')
            concrete, rebar, steel = (r[k] for k in material_fields)
            combined = rebar+steel
            if combined <= 0 or concrete <= 0:
                errors.append('materials_building: material-intensity denominator is undefined')
                continue
            fraction = steel/combined
            composition = 'low' if fraction < .1 else 'intermediate' if fraction < .5 else 'high'
            if r['steel_composition_class'] != composition:
                errors.append('materials_building: incorrect building-level steel class')
            if not math.isclose(r['structural_steel_fraction'],fraction,rel_tol=1e-6,abs_tol=1e-9):
                errors.append('materials_building: inconsistent structural steel fraction')
            model_class = r['material_model_class']
            if model_class not in ('low','intermediate','high'):
                errors.append('materials_building: unknown material model class')
            if models[r['model_id']]['occupancy'] == 'residential' and model_class != 'low':
                errors.append('materials_building: residential material model class must be low')
            derived = (concrete/r['above_ground_area_m2'], combined/concrete if model_class == 'low' else rebar/concrete,
                       0. if model_class == 'low' else steel/r['above_ground_area_m2'])
            for key, value in zip(('yc_m3_m2','yr_kg_m3','ys_kg_m2'),derived):
                if r[key] is None or not math.isclose(r[key],value,rel_tol=1e-5,abs_tol=1e-8):
                    errors.append(f'materials_building: inconsistent {key}')

        for r in tables.get('images', []):
            image = (self.directory/r['relative_path']).resolve()
            if not image.is_relative_to(self.directory) or image.name != r['model_id']+'.png':
                errors.append('images: use a confined anonymous model_id.png path')
            elif not image.is_file():
                errors.append('images: referenced PNG is missing')
            elif not _png_structure_is_valid(image):
                errors.append('images: incomplete PNG or invalid chunk CRC')
        if release:
            for name in ('building_properties','materials_building','images'):
                if {r['model_id'] for r in tables.get(name,[])} != set(models):
                    errors.append(f'{name}: incomplete model coverage')
            if {(r['model_id'],r['storey']) for r in tables.get('materials_floor',[])} != floor_keys:
                errors.append('materials_floor: incomplete storey coverage')
            for mid in models:
                model_cases = [c for c in cases.values() if c['model_id'] == mid]
                if not model_cases:
                    errors.append('analysis_cases: incomplete model coverage')
                for c in model_cases:
                    for _, storey in (key for key in floor_keys if key[0] == mid):
                        for direction in ('X','Y'):
                            for quantity in self.schema['response_units']:
                                if (mid,storey,c['case_id'],direction,quantity) not in response_keys:
                                    errors.append('responses: incomplete X/Y quantity coverage')
        return {'ok':not errors,'release_check':release,'counts':{k:len(v) for k,v in tables.items()},
                'errors':sorted(set(errors)), 'warnings':sorted(set(warnings))}
