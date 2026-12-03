#!/usr/bin/env python3
"""Generate Tables 2–7 and the localization figure data from published JSONL rows.

Requires numpy and pandas. To produce optional PNG plot panels, also install matplotlib.
The six originally collected experiment inventories are never modified.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys
import pandas as pd
import numpy as np
from reproduce_margins import analyze, load_jsonl, factorial_effects, ID_COLS

FILES={
 'Qwen':'data/qwen/qwen_harmonized_robustness_v1.jsonl',
 'Gemma':'data/gemma/gemma_harmonized_robustness_v1.jsonl',
 'Phi':'data/phi/phi_factorial_confirmatory_v1.jsonl',
 'Mistral':'data/mistral/mistral_factorial_confirmatory_v1.jsonl',
}
LOC={
 'Qwen':'qwen_localization',
 'Gemma':'gemma_localization',
}
LABELS={
 'position_effect_canonical_ids':'P-C',
 'position_effect_fragmented_ids':'P-F',
 'representation_effect_source_geometry':'R-S',
 'representation_effect_expanded_geometry':'R-E',
 'position_interaction':'Int.',
 'total_fragmentation_shift':'Total',
}
LOCAL_EFFECTS={
 'query_shift_canonical':'Query shift C',
 'query_shift_fragmented':'Query shift F',
 'filler_spread_canonical':'Filler spread C',
 'filler_spread_fragmented':'Filler spread F',
 'total_expansion_canonical':'Total expansion C',
 'total_expansion_fragmented':'Total expansion F',
 'query_shift_interaction':'Query interaction',
 'filler_spread_interaction':'Spread interaction',
}

def make_tables(root:Path):
 margins=analyze(root)
 records={name:load_jsonl(root/f) for name,f in FILES.items()}
 t2=[];t4=[];t6=[];t7=[]
 for model,frame in records.items():
  for code,val in frame.groupby('factorial_code').correct.mean().items():
   t2.append({'model':model,'condition':code,'accuracy_percent':float(val*100)})
  wide=frame.pivot_table(index=ID_COLS,columns='factorial_code',values='realized_full_tokens').reset_index()
  wide['ratio']=wide['FE']/wide['CC']
  for lang,group in wide.groupby('filler_language'):
   t4.append({'model':model,'language':lang,'min_seed':int(frame.semantic_seed.min()),'max_seed':int(frame.semantic_seed.max()),'FE_to_CC_mean':group.ratio.mean(),'FE_to_CC_min':group.ratio.min(),'FE_to_CC_max':group.ratio.max()})
  eff=factorial_effects(frame,model)
  for (lang,target),group in eff.groupby(['filler_language','target_chat_tokens']):
   item={'model':model,'language':lang,'target_tokens':int(target)}
   item.update({label:float(group[effect].mean()) for effect,label in LABELS.items()})
   t6.append(item)
  for effect,label in LABELS.items():
   means=[float(eff.loc[eff.trial_index!=i,effect].mean()) for i in sorted(eff.trial_index.unique())]
   t7.append({'model':model,'contrast':label,'min_leave_one_trial_out_mean':min(means),'max_leave_one_trial_out_mean':max(means)})
 t3=margins[margins.article_role=='factorial'].copy()
 t5=margins[margins.article_role=='localization'].copy()
 return {'table2_accuracy':pd.DataFrame(t2),'table3_factorial_margins':t3,'table4_token_inflation':pd.DataFrame(t4),'table5_localization':t5,'table6_language_by_length':pd.DataFrame(t6),'table7_leave_one_trial_out':pd.DataFrame(t7)}

def plot_localization(table5:pd.DataFrame,outdir:Path):
 try:import matplotlib.pyplot as plt
 except ImportError:
  print('Optional localization PNGs skipped (matplotlib is not installed).')
  return
 for model,experiment in LOC.items():
  frame=table5[(table5.experiment==experiment)&table5.effect.isin(LOCAL_EFFECTS)].set_index('effect')
  effects=list(LOCAL_EFFECTS)
  sub=frame.loc[effects]
  means=sub['mean'].to_numpy()
  errlo=means-sub.ci_lo.to_numpy();errhi=sub.ci_hi.to_numpy()-means
  fig,ax=plt.subplots(figsize=(8.5,4.4))
  ax.errorbar(means,np.arange(len(effects)),xerr=[errlo,errhi],fmt='o',capsize=3)
  ax.axvline(0,linewidth=1)
  ax.set_yticks(np.arange(len(effects)),[LOCAL_EFFECTS[e] for e in effects])
  ax.invert_yaxis()
  ax.set_xlabel('Paired change in gold-versus-best-distractor logit margin')
  ax.set_title(model+' — localization contrasts')
  fig.tight_layout();fig.savefig(outdir/f'figure1_{model.lower()}.png',dpi=180);plt.close(fig)

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--repo-root',type=Path,default=Path(__file__).resolve().parents[1]);p.add_argument('--write',action='store_true');p.add_argument('--plot',action='store_true');a=p.parse_args()
 tables=make_tables(a.repo_root)
 for n,df in tables.items():print(n, f'({len(df)} rows)')
 if a.write:
  out=a.repo_root/'results';out.mkdir(exist_ok=True)
  for n,df in tables.items():df.to_csv(out/(n+'.csv'),index=False)
  if a.plot:plot_localization(tables['table5_localization'],out)
  print('Generated paper result tables in',out)
