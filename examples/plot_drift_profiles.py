"""Reproduce assets/drift-profiles.png; requires Matplotlib."""
import csv

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator, ScalarFormatter

from read_drift_profiles import ROOT, load_profiles


def main():
    profiles = load_profiles()
    with (ROOT/'examples/data/analysis_cases.csv').open(encoding='utf-8') as handle:
        cases = list(csv.DictReader(handle))
    with (ROOT/'data/models.csv').open(encoding='utf-8-sig') as handle:
        models = {m['model_id']: m for m in csv.DictReader(handle)}
    plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':10,
                         'axes.spines.top':False, 'axes.spines.right':False,
                         'axes.edgecolor':'#a6b7b3', 'axes.labelcolor':'#364f4a',
                         'text.color':'#173e3a', 'xtick.color':'#536b65',
                         'ytick.color':'#536b65', 'savefig.facecolor':'white'})
    fig, axes = plt.subplots(2, 3, figsize=(13.3, 9.5))
    for ax, case in zip(axes.flat, cases):
        mid = case['model_id']
        model = models[mid]
        for direction, color in [('X', '#14838a'), ('Y', '#b87a20')]:
            rows = sorted((r for r in profiles if r['model_id'] == mid and
                           r['case_id'] == case['case_id'] and r['direction'] == direction),
                          key=lambda r:r['storey'])
            ax.plot([r['idr']*1000 for r in rows], [r['elevation_m'] for r in rows],
                    color=color, label=direction, lw=2.0)
        ax.set_title('%s  |  H = %g m\n%s  /  %s storeys' %
                     (mid, float(model['height_m']), model['occupancy'].capitalize(), model['storeys']),
                     loc='left', fontsize=11.5, pad=12, linespacing=1.6)
        ax.set_ylim(0, float(model['height_m'])*1.015)
        ax.set_xlim(left=0)
        ax.yaxis.set_major_locator(MaxNLocator(nbins=5))
        ax.xaxis.set_major_locator(MaxNLocator(nbins=4))
        fmt = ScalarFormatter(useOffset=False)
        fmt.set_scientific(False)
        ax.xaxis.set_major_formatter(fmt)
        ax.grid(color='#e6eeeb', lw=.7)
        ax.set_axisbelow(True)
        ax.set_xlabel('Interstorey drift ratio (×10⁻³)', labelpad=8)
        ax.set_ylabel('Elevation above base (m)', labelpad=8)
    handles, labels = axes.flat[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='upper right', bbox_to_anchor=(.96, .97),
               ncol=2, frameon=False, title='Original axes')
    fig.text(.06, .969, 'Interstorey drift profiles', fontsize=22, weight='bold')
    fig.text(.06, .933, 'Refined finite-element responses  /  Model-specific response-spectrum cases',
             fontsize=11, color='#536b65')
    fig.text(.06, .025, 'Six catalog buildings • Database drift values • Each panel has its own axis scale',
             fontsize=10, color='#536b65')
    fig.subplots_adjust(left=.075, right=.965, bottom=.105, top=.84, wspace=.42, hspace=.63)
    out = ROOT/'assets/drift-profiles.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(out), dpi=180)
    plt.close(fig)
    print(out.name)


if __name__ == '__main__':
    main()
