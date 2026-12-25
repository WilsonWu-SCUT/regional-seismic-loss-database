# Regional Seismic Loss Database

[中文说明](docs/README.zh-CN.md)

A 603-building catalog and a release specification for building-level and
storey-level seismic data from tall-building engineering models. The source
cohort is the complete cohort used by the latest drift-response validation.
Apartments are included in the office class.

**Current release: documentation, Python readers, CSV templates, and the verified
anonymized model catalog. Response, material, input-spectrum, modal, and image
tables are being prepared and are not included as completed research data.**

| Catalog attribute | Count |
|---|---:|
| Buildings | 603 |
| Residential | 347 |
| Office, including apartments | 256 |
| Height at or below 150 m | 364 |
| Height above 150 m | 239 |

Catalog height is the above-base analysis height used in the validation
database; the catalog storey count refers to that same analysis model. The
manuscript snapshot describes 600 buildings. That discrepancy is recorded in
the [audit](docs/zh/audit.md), rather than resolved by removing three records.

## Read the catalog

Python 3.10 or newer is sufficient; the reader has no third-party runtime
dependencies. Run from the repository directory:

```python
from seismic_database import Database

db = Database("data")
models = db.models()
office = db.models(occupancy="office")
print(len(models), len(office))  # 603, 256
print(db.read("models")[0])
```

```console
python -m seismic_database inspect data
python -m seismic_database validate data
python -m unittest discover -s tests -v
```

`validate` checks available tables and reports pending tables. Use
`validate data --release` for a complete-data release check. It currently fails
deliberately because the full data release is not yet populated. Reading a
pending table raises `DataUnavailableError`; no synthetic responses or zeros
are substituted.

## Data layout

`data/manifest.json` declares which tables are published. Each CSV template
in `templates/` defines the expected column names; the machine-readable schema
is packaged at `seismic_database/schema.json`.

| Table | Content |
|---|---|
| models | Anonymous ID, two-class occupancy, analysis height and storeys |
| building_properties | Area, mass, structure system, design intensity, design acceleration, basic wind pressure, adopted period factor |
| floors | Storey geometry, area, mass and validation selection |
| modes | Four translational modal roles and first torsional role, X/Y effective mass participation and modal direction |
| analysis_cases / spectra | Explicit input spectrum, damping and confirmed demand level |
| responses | Original X/Y values, published values, and their separate adjustment factors |
| materials_floor / materials_building | Three material totals and paper-compatible derived quantities |
| images | One anonymized static PNG per model |

Responses use the original global X/Y axes. The specification covers IDR,
acceleration, floor displacement and storey shear. The acceleration basis of
manuscript Fig. 8 was reproduced from the archive: equivalent inertia
acceleration, with 799/4780 and 1129/4780 upper-height-group errors below -20%
for the identified and uniform schemes. These reproduce 16.72% and 23.62% in
the manuscript. The manuscript also describes a total-acceleration PFA
formulation; that definition difference remains an explicit reconciliation item.

The public scope stops at building and storey aggregates. Member identities,
section dimensions, reinforcement schedules and editable model geometry are
not part of the data specification.

## Documentation

- [Scope and field definitions](docs/zh/data-specification.md)
- [Confirmed design-intensity grouping](docs/zh/design-intensity.md)
- [Processing and adjustment conventions](docs/zh/processing.md)
- [Source audit and unresolved items](docs/zh/audit.md)
- [Handoff for the computer holding the material database](docs/zh/cross-computer-handoff.md)
- [Reader examples](examples/read_database.py)

Code: MIT. Published catalog: CC BY 4.0; see [data license](DATA_LICENSE.md).
