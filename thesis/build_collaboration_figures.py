# Asset inheritance: SankeyDiagram/plot_SankeyDiagram.py and LineTrend/plot_trend.py
# (scripts and companion PNGs inspected). Inherit left-to-right semantic lanes,
# direct labels and restrained links, not their simulated data or time axes.
# Academic Figure Skill Typography Baseline — COPY VERBATIM, place at TOP of script
import matplotlib as mpl
mpl.rcParams.update({
    "font.family": "sans-serif",
    "font.sans-serif": ["Arial", "Helvetica", "Liberation Sans"],
    "font.size": 8,
    "axes.titlesize": 8,
    "axes.labelsize": 8,
    "xtick.labelsize": 7,
    "ytick.labelsize": 7,
    "legend.fontsize": 8,
    "figure.titlesize": 9,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.linewidth": 0.6,
    "xtick.direction": "out",
    "ytick.direction": "out",
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "legend.frameon": False,
})
# Academic Figure Skill Nature/Cell/Science Color Palette -- COPY VERBATIM
CATEGORICAL = ["#2166AC", "#B2182B", "#1B7837", "#F1A340", "#762A83", "#666666"]
CATEGORICAL_EXTENDED = [
    "#2166AC", "#B2182B", "#1B7837", "#F1A340", "#762A83", "#666666",
    "#4393C3", "#D6604D", "#5AAE61", "#B35806", "#9970AB", "#999999",
]
DIVERGING   = ["#2166AC", "#F7F7F7", "#B2182B"]
SEQUENTIAL  = ["#F7FBFF", "#6BAED6", "#08306B"]
ACCENT_RED  = "#B2182B"
GREY        = "#999999"
BLACK       = "#222222"
# Academic Figure Skill Export Baseline — COPY VERBATIM
mpl.rcParams.update({
    "pdf.fonttype": 42,         # TrueType font embedding
    "svg.fonttype": "none",     # editable text in SVG
    "savefig.bbox": "tight",    # trim whitespace
    "savefig.dpi": 300,
})

def save_cns_figure(fig, filename):
    """Standard Academic Figure Skill export: vector PDF + 300dpi PNG preview."""
    fig.savefig(f"{filename}.pdf", bbox_inches="tight", dpi=300)
    fig.savefig(f"{filename}.png", bbox_inches="tight", dpi=300)

import ast
import csv
import json
import os
import re
import textwrap
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get('THESIS_REVISION_DIR', Path(__file__).resolve().parent))
FIG = OUT / 'figures'
FIG.mkdir(parents=True, exist_ok=True)
E = json.loads((OUT / 'evidence.json').read_text(encoding='utf-8'))
APP = Path(os.environ.get('THESIS_APP_DIR',ROOT / 'outputs/assignment5_coding/generated_application'))
BLUE, RED, GREEN, ORANGE, PURPLE, GRAY = CATEGORICAL
registry = []

def canvas(h):
    fig, ax = plt.subplots(figsize=(6, h))
    fig.subplots_adjust(left=.01, right=.99, bottom=.01, top=.99)
    ax.set(xlim=(0, 6), ylim=(0, h))
    ax.axis('off')
    return fig, ax

def box(ax, x, y, w, h, text, color=BLUE, size=8, bold=False):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.025,rounding_size=.04',
        facecolor=color+'0D', edgecolor=color, linewidth=.8))
    ax.text(x+w/2,y+h/2,text,ha='center',va='center',fontsize=size,
        color=BLACK,weight='bold' if bold else 'normal',linespacing=1.3)

def arrow(ax, start, end, color=GRAY, dashed=False, rad=0, label=None):
    ax.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',mutation_scale=8,
        color=color,linewidth=.8,linestyle='--' if dashed else '-',
        connectionstyle=f'arc3,rad={rad}',shrinkA=3,shrinkB=3))
    if label:
        ax.text((start[0]+end[0])/2,(start[1]+end[1])/2+.05,label,
            ha='center',va='bottom',fontsize=7,color=color,
            bbox=dict(facecolor='white',edgecolor='none',pad=.3))

def finish(fig,name,source,question,note):
    save_cns_figure(fig,FIG/name)
    plt.close(fig)
    registry.append(dict(name=name,source=source,question=question,note=note,
        final_width_inches=6,formats=['pdf','png'],dpi=300))

def pipeline():
    fig,ax=canvas(6.15)
    for x,t in [(0,'INPUT'),(2.02,'AGENT / PROCESS'),(4.05,'OUTPUT')]:
        ax.text(x+.92,5.95,t,ha='center',weight='bold',color=BLUE)
    rows=[
      ('Instructor class + ER source\nSource terminology preserved',
       'Requirements Agent\nLocal LLM + human review',
       'Optimized requirements\n13 FR + 10 DIR + 4 NFR'),
      ('Requirements package\nOriginal UML / schema sections',
       'Modelling stage\nProgrammatic extraction\nand diagram routing',
       'Use-case + class UML\nER model + inventories\n13 UC / 13 CL / 19 TB'),
      ('Requirements directly\nfrom requirements stage\nFull raw modelling artifacts',
       'Design Agent\nOne architect role\nMultiple detailed task passes',
       'High- and low-level design\nServices / APIs / UI / DDL\nSource-ID references'),
      ('27 requirement IDs\n13 UC / 13 CL / 19 TB\nSelected design text',
       'Coding crew\nCoding role + SQL role\nSequential local inference',
       'Manifest + acknowledgement\nBuilder + engineering revisions\nPython / SQL / mapping files')]
    for i,row in enumerate(rows):
        y=4.72-i*1.27
        for j,t in enumerate(row):
            box(ax,.04+j*2.02,y,1.85,.93,t,[BLUE,PURPLE,GREEN][j],7.8,j==1)
        arrow(ax,(1.90,y+.47),(2.04,y+.47),BLUE)
        arrow(ax,(3.93,y+.47),(4.06,y+.47),GREEN)
        if i<3:
            arrow(ax,(5.0,y-.02),(.95,y-.31),GRAY,dashed=True)
    box(ax,.15,.02,5.7,.47,'Human review: compare contracts, assign class owners, correct code and retain versions',ORANGE,7.6)
    finish(fig,'fig_pipeline',[
      'src/requirements_agent.py','src/assignment3_multi_agent.py',
      'src/assignment4_design_agent.py','src/assignment5_coding_agent.py'],
      'What directly enters and leaves each stage?',
      'Role/process schematic derived from source; not an inference timing plot. No Testing Agent stage.')

def versions():
    fig,ax=plt.subplots(figsize=(6,3.1))
    fig.subplots_adjust(left=.11,right=.89,bottom=.2,top=.82)
    labels=['Raw agent output','Human reviewed','Optimized handoff']
    for group,col,mark,style in [('FR',BLUE,'o','-'),('DIR',GREEN,'s','--'),('NFR',PURPLE,'^',':')]:
        vals=[v['counts'][group] for v in E['versions']]
        ax.plot(range(3),vals,style,color=col,marker=mark,lw=1.4,label=group)
        for i,v in enumerate(vals):
            ax.annotate(str(v),(i,v),xytext=(0,7),textcoords='offset points',ha='center',color=col)
    ax.set(xticks=range(3),xticklabels=labels,ylim=(0,16),yticks=range(0,17,4),ylabel='Unique requirement IDs')
    ax.legend(ncol=3,loc='lower left',bbox_to_anchor=(0,1.02),borderaxespad=0)
    ax.spines[['top','right']].set_visible(False)
    for i,total in enumerate([22,25,27]):
        ax.text(i,15,f'Total {total}',ha='center',fontsize=7.5)
    finish(fig,'fig_requirement_versions',[v['source'] for v in E['versions']],
      'How does the documented inventory change between versions?',
      'Three artifact snapshots, not three independent runs. No uncertainty interval or significance test applies.')

def functional_trace():
    fig,ax=canvas(7.05)
    for x,t in [(.92,'REQUIREMENT'),(2.74,'DESIGN USE CASE(S)'),(4.95,'CODE ENTRY POINT')]:
        ax.text(x,6.88,t,ha='center',weight='bold',color=BLUE,fontsize=7.8)
    for i,r in enumerate(E['functional_links']):
        y=6.24-i*.47
        box(ax,.03,y,1.62,.37,textwrap.fill(r['requirement_id']+' '+r['purpose'],28),BLUE,7.1)
        u=r['use_case_ids'].replace(', ',' / ')
        box(ax,1.91,y,1.66,.37,u,PURPLE,7.5)
        name=r['function_name'].replace('_','_\n',1) if len(r['function_name'])>27 else r['function_name']
        box(ax,3.84,y,2.1,.37,name,GREEN,7.1)
        arrow(ax,(1.67,y+.18),(1.89,y+.18),BLUE)
        arrow(ax,(3.60,y+.18),(3.82,y+.18),GREEN)
    ax.text(3,.03,'Declared CSV relationships; class ownership and actual calls are inspected separately.',
        ha='center',fontsize=7,color=GRAY)
    finish(fig,'fig_fr_design_code','outputs/assignment5_coding/fr_function_traceability.csv',
      'Do all 13 original FR contracts resolve to a design use case and code entry point?',
      'All 13 CSV rows shown; structural traceability is not a behavioral completion score.')

def crosscutting():
    fig,ax=canvas(6.7)
    groups=[
      ('DIR-01 / DIR-02 / DIR-03','Artifact / Stakeholder / Link','schema.sql: three primary keys'),
      ('DIR-04 / DIR-05','ArtifactType / TraceLinkKind','schema.sql: UNIQUE catalogs'),
      ('DIR-06','Version relationships','schema.sql: artifact_version FKs'),
      ('DIR-07','TraceEvidence relationships','schema.sql: trace_evidence FKs'),
      ('DIR-08','Rule junction relationships','schema.sql: composite PKs + FKs'),
      ('DIR-09','Six Artifact subtypes','schema.sql: six PK/FK subtype IDs'),
      ('DIR-10','StructuredTimestamp','isValid + SQL ranges (not identical)'),
      ('NFR-01','Schema integrity','schema.sql: declared constraints'),
      ('NFR-02','Version / timestamp boundary','sqlserver_database.py: transaction'),
      ('NFR-03','Concurrent consistency','Transaction mechanism; target unmeasured'),
      ('NFR-04','Version / evidence audit','Creator + time references in persistence')]
    for x,t in [(.8,'SOURCE IDS'),(2.65,'DESIGN CONCERN'),(4.95,'IMPLEMENTATION EVIDENCE')]:
        ax.text(x,6.47,t,ha='center',weight='bold',fontsize=7.6,color=BLUE)
    for i,(req,des,code) in enumerate(groups):
        y=5.83-i*.50
        # Keep the complete rounded border inside the axes: the old x=.02
        # was smaller than the .025 box padding and clipped the left edge.
        box(ax,.08,y,1.49,.37,req,BLUE,7.3)
        box(ax,1.82,y,1.73,.37,textwrap.fill(des,25),PURPLE,7.1)
        box(ax,3.82,y,2.12,.37,textwrap.fill(code,30),GREEN,7.1)
        arrow(ax,(1.59,y+.18),(1.8,y+.18),BLUE)
        arrow(ax,(3.57,y+.18),(3.8,y+.18),GREEN)
    ax.text(3,.12,'All 10 DIR + 4 NFR IDs included. Mechanism presence does not prove a quality target.',
        ha='center',fontsize=7,color=GRAY)
    finish(fig,'fig_crosscutting_trace',['outputs/02_requirements_optimized.md',
      'outputs/assignment5_coding/generated_application/schema.sql',
      'outputs/assignment5_coding/generated_application/sqlserver_database.py'],
      'Where are the remaining 14 non-FR contracts represented?',
      'Author source-based mapping, not an additional agent output. NFR-03 remains unmeasured.')

def classes():
    fig,ax=canvas(7.1)
    for x,t in [(.89,'MODEL CLASS'),(2.82,'PYTHON SOURCE FILE'),(5.02,'MODELED OPERATIONS')]:
        ax.text(x,6.91,t,ha='center',weight='bold',color=BLUE,fontsize=7.7)
    for i,c in enumerate(E['classes']):
        y=6.23-i*.47
        box(ax,.03,y,1.65,.38,c['class_id']+'\n'+c['class_name'],BLUE,7.3)
        fn=Path(c['python_file']).name
        box(ax,1.92,y,1.85,.38,fn,GREEN,7.1)
        ops=c['uml_methods'].replace('; ','\n')
        if not ops or ops.lower() in ['none','inherited']:
            ops='inherits Artifact behavior'
        ops=textwrap.fill(ops,29) if '\n' not in ops else ops
        box(ax,4.02,y,1.9,.38,ops,PURPLE,7.0)
        arrow(ax,(1.70,y+.19),(1.90,y+.19),BLUE)
        arrow(ax,(3.79,y+.19),(4.00,y+.19),GREEN)
    ax.text(3,.02,'Six concrete subtypes inherit Artifact. Helper methods are not counted as new UML operations.',ha='center',fontsize=7,color=GRAY)
    finish(fig,'fig_class_code_ownership',['outputs/assignment5_coding/class_code_traceability.csv','generated_application/domain/*.py'],
      'Which file owns each of the 13 modeled classes?',
      'All class rows shown. Inheritance verified from Python AST; TestArtifact is domain data, not a testing phase.')

def invocation():
    fig,ax=canvas(5.9)
    boxes=[
     (.1,4.85,1.75,.66,'Browser / ConsoleService\nvalidate existing link',BLUE),
     (2.13,4.85,1.75,.66,'FR facade\nvalidate_trace_link',BLUE),
     (4.1,4.85,1.75,.66,'TraceLinkService\nvalidateTraceLink',BLUE),
     (2.13,3.48,3.73,.72,'ConsoleRepository._validate_trace_link\nHydrate actual source / target types, kind and permissions',GREEN),
     (2.13,2.18,1.75,.7,'TraceabilityLink.validate\nOwning domain operation',GREEN),
     (4.1,2.18,1.75,.7,'TraceabilityRule.isLinkValid\nID, kind and type checks',GREEN),
     (2.13,.88,3.73,.7,'SQL transaction: persist VALID / BROKEN for stored link\nRead-only eligibility: return result without row mutation',GREEN),
     (.1,1.95,1.58,1.16,'Legacy adapter\nSQL membership query\nDomain invocation\nnot unified',ORANGE)]
    for x,y,w,h,t,c in boxes: box(ax,x,y,w,h,t,c,7.6)
    arrow(ax,(1.87,5.18),(2.11,5.18),BLUE)
    arrow(ax,(3.9,5.18),(4.08,5.18),BLUE)
    arrow(ax,(4.98,4.82),(4.98,4.22),GREEN)
    arrow(ax,(3.0,3.45),(3.0,2.91),GREEN)
    arrow(ax,(3.9,2.53),(4.08,2.53),GREEN)
    arrow(ax,(4.98,2.15),(4.98,1.61),GREEN)
    arrow(ax,(4.1,4.85),(.9,3.13),ORANGE,True,rad=.3)
    ax.text(.95,3.75,'Legacy repository\ninstance',ha='center',fontsize=7.5,color=ORANGE)
    ax.text(3,.28,'Solid: current web repository route. Dashed: alternate legacy route still present.',ha='center',fontsize=7.3,color=GRAY)
    finish(fig,'fig_actual_validation_calls',[
      'generated_application/application/services.py','generated_application/webapp/repository.py',
      'generated_application/domain/traceability_link.py','generated_application/domain/traceability_rule.py'],
      'Does the current browser path actually invoke the modeled validation owners?',
      'Static source call reconstruction, not a runtime trace. Repository instance determines the execution branch.')

def handoff():
    fig,ax=canvas(5.9)
    labels=[
      '1  DESIGN_AGENT_SEND\nIDs + selected design body; SHA-256 ba1a3f56...48e706ab',
      '2  CODING_AGENT_RECEIVE\nSame recorded payload hash: identity at this boundary',
      '3  CODING_AGENT_SEND_SQLSERVER\n19-table request; PENDING_CONNECTION_CONFIGURATION',
      '4  SQLSERVER_AGENT_ACKNOWLEDGE\nStill pending; model text is not a database execution result']
    for i,t in enumerate(labels):
        y=4.7-i*1.02
        box(ax,.18,y,5.62,.69,t,BLUE if i<2 else ORANGE,8)
        if i<3: arrow(ax,(3,y-.03),(3,y-.29),GRAY)
    box(ax,.18,.12,5.62,.81,'Separate saved SQL execution record: PASS; 19 verified tables\nNot a new database connection during this thesis revision',GREEN,8)
    arrow(ax,(3,1.61),(3,.96),GRAY,True,label='later evidence boundary; no duration inferred')
    finish(fig,'fig_agent_handoff',['outputs/assignment5_coding/coding_agent_communication_log.json',
      'outputs/assignment5_coding/sqlserver_execution_evidence.json'],
      'What does each communication and execution record actually establish?',
      'Four ordinal log events share one timestamp. No latency, cost or speedup is derived.')

def schema():
    sql=(APP/'schema.sql').read_text(encoding='utf-8-sig')
    tables={m.group(1):m.group(2) for m in re.finditer(r'CREATE TABLE (\w+) \((.*?)\);',sql,re.S)}
    edges=[]
    for child,body in tables.items():
        for m in re.finditer(r'FOREIGN KEY\s*\(([^)]+)\)\s*REFERENCES\s+(\w+)\(([^)]+)\)',body):
            edges.append((child,m.group(2),m.group(1)))
    assert len(tables)==19 and len(edges)==23
    ids={t['name']:t['id'] for t in E['design']['tables']}
    groups=[
      ('fig_er_core',list(tables)[:6]+['artifact_version','traceability_link','trace_evidence'],
       {'artifact_type':(.2,4.7),'trace_link_kind':(2.15,4.7),'trace_status':(4.1,4.7),
        'artifact':(.2,3.1),'traceability_link':(2.15,3.1),'trace_evidence':(4.1,3.1),
        'artifact_version':(.2,1.4),'structured_timestamp':(2.15,.15),'stakeholder':(4.1,.15)},
        {'artifact','artifact_version','traceability_link','trace_evidence'}),
      ('fig_er_subtypes',['artifact']+list(tables)[6:12],
       {'artifact':(4.05,2.45),**{n:(.15,4.65-i*.89) for i,n in enumerate(list(tables)[6:12])}},set(list(tables)[6:12])),
      ('fig_er_junctions',['traceability_rule','rule_allowed_link_kind_junction','trace_rule_artifacttype_junction',
       'req_stakeholder_junction','trace_link_kind','artifact_type','artifact_requirement','stakeholder'],
       {'traceability_rule':(2.1,4.6),'rule_allowed_link_kind_junction':(.2,3.0),
        'trace_rule_artifacttype_junction':(4.1,3.0),'trace_link_kind':(.2,1.55),
        'artifact_type':(4.1,1.55),'req_stakeholder_junction':(2.1,1.55),
        'artifact_requirement':(.2,.08),'stakeholder':(4.1,.08)},
       {'rule_allowed_link_kind_junction','trace_rule_artifacttype_junction','req_stakeholder_junction'})]
    records=[]
    for fname,names,pos,children in groups:
        fig,ax=canvas(5.8)
        drawn=[]
        for ch,pa,col in edges:
            if ch not in children:continue
            a=pos[ch];b=pos[pa]
            # Parallel endpoint FKs have different curvature and labels.
            rad=.12 if col=='source_artifact_id' else -.12 if col=='target_artifact_id' else 0
            ac=(a[0]+.785,a[1]+.4);bc=(b[0]+.785,b[1]+.4)
            dx=bc[0]-ac[0];dy=bc[1]-ac[1]
            scale=min(.81/abs(dx) if dx else 99,.43/abs(dy) if dy else 99)
            start=(ac[0]+dx*scale,ac[1]+dy*scale)
            end=(bc[0]-dx*scale,bc[1]-dy*scale)
            arrow(ax,start,end,GRAY,rad=rad)
            mx=(start[0]+end[0])/2;my=(start[1]+end[1])/2
            if fname=='fig_er_subtypes':
                mx=start[0]+(end[0]-start[0])*.25
                my=start[1]+(end[1]-start[1])*.25
            if col in ['source_artifact_id','target_artifact_id']:
                my+=.18 if col.startswith('source') else -.18
            ax.text(mx,my,textwrap.fill(col.replace('_',' '),20),fontsize=6.8,
                ha='center',va='center',bbox=dict(facecolor='white',edgecolor='none',pad=.4))
            drawn.append((ch,pa,col))
        for n in names:
            x,y=pos[n]
            # Table names are retained exactly, split only at underscores.
            label=ids[n]+'\n'+textwrap.fill(n.replace('_','_ '),23)
            box(ax,x,y,1.57,.8,label,BLUE if n in children else GREEN,7.3)
        ax.text(3,5.66,'Foreign-key arrows: referencing child -> referenced parent',ha='center',fontsize=7.3,color=GRAY)
        finish(fig,fname,'generated_application/schema.sql',
          'How do the actual SQL foreign keys connect the tables?',
          f'{len(drawn)} foreign keys in this view. Duplicate reference nodes retained across views for readability.')
        records.extend(drawn)
    assert sorted(records)==sorted(edges)
    with (OUT/'schema_relationships.csv').open('w',newline='',encoding='utf-8') as f:
        w=csv.writer(f);w.writerow(['child_table','parent_table','foreign_key_column']);w.writerows(edges)

def demo():
    rows=E['demo_csv']
    nodes=sorted({r[k] for r in rows for k in ['source_id','target_id']})
    assert len(rows)==7 and len(nodes)==6
    fig,ax=canvas(5.4)
    ax.text(.92,5.15,'SOURCE ARTIFACT',ha='center',weight='bold',color=BLUE)
    ax.text(5.03,5.15,'TARGET ARTIFACT',ha='center',weight='bold',color=BLUE)
    for i,r in enumerate(rows):
        y=4.44-i*.61
        box(ax,.07,y,1.75,.42,r['source_id'],GREEN,8,True)
        box(ax,4.15,y,1.75,.42,r['target_id'],GREEN,8,True)
        arrow(ax,(1.85,y+.21),(4.12,y+.21),BLUE)
        ax.text(3,y+.30,r['link_id'].replace('UI-DEMO-','')+'  '+r['kind_name'],fontsize=7.7,ha='center')
    ax.text(3,.17,'All 7 CSV rows; 6 unique IDs. Repeated nodes are shown per relationship for clarity.',ha='center',fontsize=7,color=GRAY)
    finish(fig,'fig_demo_relationships','outputs/assignment5_coding/ui_evidence/browser-export.csv',
      'What relationships are present in the saved application export?',
      'All CSV rows retained, with no fabricated nodes, links or measurements.')

if __name__=='__main__':
    pipeline();versions();functional_trace();crosscutting();classes();invocation();handoff();schema();demo()
    (OUT/'figure_registry.json').write_text(json.dumps(registry,indent=2),encoding='utf-8')
    print(json.dumps({'figures':len(registry),'source':str(OUT/'evidence.json')},indent=2))
