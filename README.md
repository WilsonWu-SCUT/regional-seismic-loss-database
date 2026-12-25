# Regional Seismic Loss Database

[中文说明](docs/README.zh-CN.md)

A curated reference dataset of **603 tall-building engineering models**: 347 residential buildings
and 256 office buildings, including apartments. Anonymous building identifiers
connect building properties, storeys, modal properties, input spectra, seismic
responses and material quantities.

## Buildings at a glance

![Six real structural models from the catalog, spanning residential and office buildings with analysis heights of 61.1 to 280 metres](assets/building-models.png)

Six examples from the catalog. Each panel is independently scaled. Only static
illustrations are distributed; model geometry and member records are outside
the dataset scope.

## Interstorey drift profiles

![Original X and Y interstorey drift profiles for the same six refined engineering models](assets/drift-profiles.png)

The profiles are **refined finite-element model responses**, using the original
global X/Y axes. Each building has its own response-spectrum analysis case;
the figure shows the distribution with height at those model-specific conditions.
The horizontal axis shows drift ratio in percent; the CSV stores dimensionless ratios.
Profiles include every storey in each building's analysis range.
[Example values and case parameters](examples/data/README.md) accompany the
figure, together with a [plotting example](examples/plot_drift_profiles.py).

## Available data

Version 0.5.0 includes the **complete anonymous catalog**, six building
illustrations, 514 example storey-direction drift values, six first-translational modal records, CSV templates and a
Python reader. The complete response, input-spectrum, modal and material tables
are not yet released. The illustration subset is separate from those full tables.

| Catalog attribute | Count |
|---|---:|
| Buildings | 603 |
| Residential | 347 |
| Office, including apartments | 256 |
| Analysis height at or below 150 m | 364 |
| Analysis height above 150 m | 239 |

Height is measured above the analysis base; storeys refer to the same range.

## Read the data

The reader requires Python 3.10 or newer and has no third-party runtime dependencies.
Run from the repository directory:

```python
from seismic_database import Database

db = Database("data")
print(len(db.models()))                       # 603
print(len(db.models(occupancy="office")))     # 256
print(db.read("models")[0])
```

```console
python -m seismic_database inspect data
python -m seismic_database validate data
python examples/read_drift_profiles.py
```

`data/manifest.json` lists table availability. Reading an unreleased table raises
`DataUnavailableError`. `validate data --release` additionally checks completeness
of all full-data tables.

## Data organization

| Table | Content |
|---|---|
| models | Anonymous ID, occupancy, analysis height and storey count |
| building_properties | Structure system, area, mass, design intensity and acceleration, basic wind pressure |
| floors | Storey height, elevation, area and mass |
| modes | Case-linked modal periods, period reduction factors, four translational roles, first torsional mode, mass participation and direction |
| analysis_cases / spectra | Input spectrum, damping and earthquake demand level |
| responses | Refined-model X/Y drift, acceleration, horizontal displacement and storey shear |
| materials_floor / materials_building | Concrete, reinforcement and structural steel totals and material intensities |
| images | Anonymous static building illustrations |

Response records identify their physical quantity, units, analysis case and
source. `value` is the database response for the stated case. Input-spectrum
parameters and storey-shear design coefficients are defined separately. The
reader returns the recorded value without additional scaling.

## Documentation

- [Scope and field definitions](docs/zh/data-specification.md)
- [Seismic design conditions](docs/zh/design-intensity.md)
- [Response and input-spectrum definitions](docs/zh/response-definitions.md)
- [Data contribution guide](docs/zh/publishing.md)
- [Reader example](examples/read_database.py)

Code and documentation: MIT. Published data and building illustrations:
[CC BY 4.0](DATA_LICENSE.md). Please cite the repository and the exact version used.
