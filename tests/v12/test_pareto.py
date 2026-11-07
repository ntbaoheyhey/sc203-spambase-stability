import subprocess,sys

def run_isolated(code):
 setup="import sys; sys.path.insert(0,'scripts/v12'); import numpy as np; from pilot import project,fit_cv\n"
 subprocess.run([sys.executable,'-c',setup+code],check=True,capture_output=True,text=True)

def test_hard_mask_and_tie():
 run_isolated('y=np.zeros((2,6,5));y[:,4,4]=1;y[0,[2,3],4]=1;y[1,0,4]=.8\n# Infeasible nearest point must not be chosen; ties choose lower alpha.\nassert project([.625,0],y,1).tolist()==[2,4]\nassert project([0,0],y,1,False).tolist()==[0,0]')

def test_validation_reference_targets_do_not_change_fold_prediction():
 run_isolated("\nrng=np.random.default_rng(7);n=20;y=rng.normal(size=(n,6,5));y[:,:,4]=1\nxx={'spec-stats':rng.normal(size=(n,27))};folds=np.arange(n)%5;rows=[{'source_id':str(i)} for i in range(n)]\ns={'variant':'C','family':'GBM','features':'spec-stats','alpha_max':1,'leaves':7,'lr_gbm':.1,'l2':.1}\np,_=fit_cv(rows,y,xx,folds,s);modified=y.copy();modified[folds==0,:,:4]*=-100\nq,_=fit_cv(rows,modified,xx,folds,s)\nassert np.array_equal(p[folds==0],q[folds==0])")
