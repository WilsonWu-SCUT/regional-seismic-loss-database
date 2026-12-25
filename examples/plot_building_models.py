"""Reproduce assets/building-models.png from the public PNGs; requires Matplotlib."""
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

ROOT=Path(__file__).resolve().parents[1]

def main():
    with (ROOT/'data/models.csv').open(encoding='utf-8-sig') as f:
        models={r['model_id']:r for r in csv.DictReader(f)}
    with (ROOT/'examples/data/analysis_cases.csv').open(encoding='utf8') as f:
        ids=[r['model_id'] for r in csv.DictReader(f)]
    groups=[('Residential',[m for m in ids if models[m]['occupancy']=='residential'],.56,.30,.89),
            ('Office',[m for m in ids if models[m]['occupancy']=='office'],.115,.32,.475)]
    plt.rcParams.update({'font.family':'DejaVu Sans','text.color':'#143237','savefig.facecolor':'white'})
    fig=plt.figure(figsize=(16,10),facecolor='white')
    fig.text(.045,.963,'Building configurations',fontsize=24,weight='bold')
    fig.text(.045,.923,'100–200 m analysis height | Eight models from the 602-building catalog',fontsize=12,color='#62777a')
    for label,selected,baseline,max_height,heading_y in groups:
        fig.text(.045,heading_y,label,fontsize=17,weight='bold')
        max_h=max(float(models[mid]['height_m']) for mid in selected)
        for i,mid in enumerate(selected):
            m=models[mid];center=.155+i*.23
            height=max_height*float(m['height_m'])/max_h
            width=height*10/16*700/720
            ax=fig.add_axes([center-width/2,baseline,width,height])
            ax.imshow(plt.imread(ROOT/'data/images'/(mid+'.png')));ax.axis('off')
            fig.text(center,baseline-.022,mid,ha='center',fontsize=12,weight='bold')
            fig.text(center,baseline-.047,'H = %g m | %s storeys' % (float(m['height_m']),m['storeys']),ha='center',fontsize=10,color='#62777a')
    colors=['#14838a','#e6bc58','#b0d99c','#5ab1a3','#91b1ad']
    labels=['Beams','Columns','Walls','Coupling beams','Braces']
    fig.legend(handles=[Patch(facecolor=c,label=l) for c,l in zip(colors,labels)],loc='lower center',bbox_to_anchor=(.51,.004),ncol=5,frameon=False,fontsize=10)
    fig.text(.045,.015,'Static illustrations; each view is independently scaled.',fontsize=9,color='#62777a')
    out=ROOT/'assets/building-models.png';fig.savefig(out,dpi=180);plt.close(fig);print(out.name)

if __name__=='__main__':main()
