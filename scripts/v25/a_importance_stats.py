"""Config-level importance; called only by hash-locked Kaggle workers."""
from itertools import combinations
import numpy as np

SEED=20261116
FOREST=dict(n_estimators=64,max_depth=64,min_samples_split=2,min_samples_leaf=1,
            max_features=1.0,bootstrap=True,random_state=SEED,n_jobs=1)


def categorical_matrix(configs,space):
    names=sorted(space)
    assert configs and names and all(len(space[k])>=2 for k in names)
    encoded=[]
    for config in configs:
        assert set(config['params'])==set(names)
        row=[]
        for name in names:
            value=config['params'][name];levels=space[name]
            assert value in levels and len(set(levels))==len(levels)
            row.extend(float(value==level) for level in levels)
        encoded.append(row)
    return np.asarray(encoded,dtype=np.float64),names


def validate_joint(configs,outcomes):
    ids=[c['id'] for c in configs]
    assert len(ids)==len(set(ids))==40 and set(ids)=={f'J{i:02d}' for i in range(40)}
    assert all(c['family']=='joint' for c in configs)
    assert set(outcomes)==set(ids)
    for cid,value in outcomes.items():
        assert value['n_sources']==64 and value['official_split']=='train'
        assert np.isfinite(value['value'])
    return np.array([outcomes[cid]['value'] for cid in ids],dtype=np.float64)


def seed_floor(source_values):
    values=np.asarray(source_values,dtype=np.float64)
    assert values.shape[0]==5 and values.ndim==2 and values.shape[1]>1
    assert np.isfinite(values).all()
    diffs=[float(np.mean(values[a]-values[b])) for a,b in combinations(range(5),2)]
    return dict(floor95=float(np.quantile(np.abs(diffs),.95)),paired_mean_differences=diffs,
                variance_of_seed_means=float(np.var(values.mean(axis=1),ddof=1)),
                mean_within_source_seed_variance=float(np.mean(np.var(values,axis=0,ddof=1))),
                n_sources=values.shape[1],n_seeds=5,n_pairs=10,
                definition='95th percentile of absolute paired-source mean differences across 10 seed pairs')


def leave_one_config_out(x,y,ids):
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.metrics import r2_score,mean_absolute_error,mean_squared_error
    assert x.shape[0]==len(y)==len(ids)==40 and len(set(ids))==40
    predictions=[];baseline=[];folds=[]
    for held in range(40):
        keep=np.arange(40)!=held
        model=RandomForestRegressor(**FOREST).fit(x[keep],y[keep])
        prediction=float(model.predict(x[held:held+1])[0]);mean=float(y[keep].mean())
        predictions.append(prediction);baseline.append(mean)
        folds.append(dict(held_out=ids[held],training_configs=[ids[i] for i in np.flatnonzero(keep)],
                          observed=float(y[held]),prediction=prediction,baseline_mean39=mean))
    def metrics(pred):
        return dict(r2=float(r2_score(y,pred)),mae=float(mean_absolute_error(y,pred)),
                    mse=float(mean_squared_error(y,pred)))
    rf=metrics(predictions);null=metrics(baseline)
    return dict(forest=rf,baseline_mean39=null,folds=folds,
                reliable_for_interpretation=rf['mse']<null['mse'] and rf['mae']<null['mae'],
                n_folds=40,unit='config',hyperparameters=FOREST,tuned=False)


def shares(raw):
    assert all(np.isfinite(v) and v>=0 for v in raw.values())
    total=float(sum(raw.values()))
    return {name:float(value/total) for name,value in raw.items()} if total>0 else None


def importance(configs,space,outcomes,direction):
    assert direction in ['minimize','maximize']
    y=validate_joint(configs,outcomes)
    x,names=categorical_matrix(configs,space)
    if np.ptp(y)==0:
        return dict(status='NA_CONSTANT_OUTCOME',n_configs=40,fanova=None,ped_anova=None,
                    cross_validation=None,reliable_for_interpretation=False)
    import optuna
    from optuna.distributions import CategoricalDistribution
    from optuna.importance import FanovaImportanceEvaluator,PedAnovaImportanceEvaluator,get_param_importances
    from optuna._transform import _SearchSpaceTransform
    assert optuna.__version__=='4.5.0'
    optuna.logging.set_verbosity(optuna.logging.WARNING)
    distributions={name:CategoricalDistribution(space[name]) for name in names}
    transform=_SearchSpaceTransform(distributions,transform_log=False,transform_step=False)
    # Match the exact one-hot representation used by the pinned fANOVA evaluator.
    assert np.array_equal(x,np.array([transform.transform(c['params']) for c in configs]))
    study=optuna.create_study(direction=direction)
    for config,value in zip(configs,y):
        study.add_trial(optuna.trial.create_trial(params=config['params'],distributions=distributions,
                        value=float(value),user_attrs={'config_id':config['id'],'n_sources':64}))
    raw_f=get_param_importances(study,params=names,normalize=False,
        evaluator=FanovaImportanceEvaluator(n_trees=64,max_depth=64,seed=SEED))
    raw_p=get_param_importances(study,params=names,normalize=False,
        evaluator=PedAnovaImportanceEvaluator(baseline_quantile=.25,evaluate_on_local=False))
    cv=leave_one_config_out(x,y,[c['id'] for c in configs])
    loss=y if direction=='minimize' else -y
    cutoff=float(np.sort(loss)[9]);n_top=int(np.sum(loss<=cutoff))
    assert n_top>=10
    return dict(status='COMPLETE_CONFIG_IMPORTANCE',n_configs=40,n_sources_per_config=64,direction=direction,
                factor_levels=space,factor_order=names,encoding='one_hot_all_locked_categorical_levels',
                fanova=dict(raw=raw_f,normalized=shares(raw_f),interpretation='surrogate main-factor variance shares'),
                ped_anova=dict(raw=raw_p,normalized=shares(raw_p),baseline_quantile=.25,
                               evaluate_on_local=False,n_top_including_ties=n_top),
                cross_validation=cv,reliable_for_interpretation=cv['reliable_for_interpretation'],
                causal_claim=False,selection_on_test=False)
