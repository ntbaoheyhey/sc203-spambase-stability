# H4 — bảng aggregate Kaggle đã verified

Render 2026-11-19T19:52:40.964845+00:00. Các số và quyết định dưới đây được sao chép từ result đã verified; không tính lại CI, metric, bootstrap hoặc verdict trên Mac.

[Result gốc](../../../outputs/v25/jobs/v30-h4-aggregate-r1/collected/h4-aggregate/result.json) · [Proof](../../../outputs/v30/provenance/v30-h4-aggregate-r1_verified.json) · [Prereg](../prereg/H4.md).

Result SHA256 `aba9c0daceb46a549b4bc23dfa1cc010c936ca581f6e3782e06334334c0f069e`; ref `hoangan269/sc203-v30-h4-aggregate-r1`; cohort `36aa79528bea47fb109e3538dc184375f1148226fcd51d4f2436951e5b6e861f`; n=16 TRAIN tái dùng. 10000 draws/seed20261119 giữ theo worker. Không official test hoặc listening.

## Quyết định từ worker, không diễn giải lại gate

```json
{
  "verdict": "NO_RESOLVED_MECHANISM",
  "decisions": {
    "P": {
      "verdict": "UNRESOLVED",
      "reason": "Intervals include zero, endpoint disagreement or alignment sensitivity"
    },
    "C": {
      "verdict": "UNRESOLVED",
      "reason": "Intervals include zero, endpoint disagreement or alignment sensitivity"
    },
    "I": {
      "verdict": "UNRESOLVED",
      "reason": "Intervals include zero, endpoint disagreement or alignment sensitivity"
    }
  },
  "primary_family_size": 6,
  "adjusted_quantiles": [
    0.004166666666666667,
    0.9958333333333333
  ]
}
```

## h4 / contrasts

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| raw/P/head/pq | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| raw/P/head/visqol | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| raw/P/head/mel_ssim | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| raw/P/head/kl | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| raw/P/tail/pq | 16 | 0.0058087557554244995 | [-0.03836973682045937, 0.046853029727935785] | [-0.055043299868702884, 0.05708961002528659] | [] | COMPLETE |
| raw/P/tail/visqol | 16 | 0.004316545937500013 | [-0.00864602602343747, 0.016559973757812513] | [-0.013117211007812497, 0.020251943222656294] | [] | COMPLETE |
| raw/P/tail/mel_ssim | 16 | 0.00016978149523635445 | [-0.006957136028807249, 0.006295982945949975] | [-0.00948130933212416, 0.007969492241535979] | [] | COMPLETE |
| raw/P/tail/kl | 16 | -0.0001392837439198047 | [-0.0002416140187960991, -4.4960643754166093e-05] | [-0.0002784412305118167, -1.6329375102941423e-05] | [] | COMPLETE |
| raw/P/whole/pq | 16 | 0.0018975883722305298 | [-0.012803329154849052, 0.015544639155268668] | [-0.018385392799973487, 0.018937150202691523] | [] | COMPLETE |
| raw/P/whole/visqol | 16 | 0.0007177709374998897 | [-0.0041186467239584705, 0.005245395083333234] | [-0.0058298298802084685, 0.006662538238281142] | [] | COMPLETE |
| raw/P/whole/mel_ssim | 16 | 9.405616019820401e-05 | [-0.0020006177938936506, 0.0019319134298988534] | [-0.0027667736514125174, 0.002459808403749188] | [] | COMPLETE |
| raw/P/whole/kl | 16 | -2.586617847555317e-05 | [-6.49669682388776e-05, 8.76910930855956e-06] | [-8.299469868688902e-05, 1.8306771517018204e-05] | [] | COMPLETE |
| raw/C/head/pq | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| raw/C/head/visqol | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| raw/C/head/mel_ssim | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| raw/C/head/kl | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| raw/C/tail/pq | 16 | 0.010225102305412292 | [-1.8868222832679625e-05, 0.023762603104114526] | [-0.0017360920086503028, 0.029312388785183403] | [] | COMPLETE |
| raw/C/tail/visqol | 16 | -0.0005307453125000111 | [-0.0029208466796876195, 0.0017878359140625088] | [-0.0037878784687500307, 0.0025744993476561856] | [] | COMPLETE |
| raw/C/tail/mel_ssim | 16 | 0.0003976665062797643 | [-0.0017591964343755993, 0.002555796859886606] | [-0.002637495993186353, 0.003339173936338134] | [] | COMPLETE |
| raw/C/tail/kl | 16 | 2.231894904980436e-05 | [-6.711938840453513e-06, 5.697097049051081e-05] | [-1.3983556254970608e-05, 6.935207766218805e-05] | [] | COMPLETE |
| raw/C/whole/pq | 16 | 0.0034168213605880737 | [3.6142766475677822e-06, 0.00790700875222683] | [-0.0005451470613479614, 0.009751677140593525] | [] | COMPLETE |
| raw/C/whole/visqol | 16 | -1.5526354166600642e-05 | [-0.0006613752265623985, 0.0005978337083333716] | [-0.0008998696523435807, 0.0008404868372396438] | [] | COMPLETE |
| raw/C/whole/mel_ssim | 16 | 0.0002603563760302241 | [-0.0004429495895387693, 0.0010161696931396812] | [-0.0006901805597998733, 0.0012833122309455216] | [] | COMPLETE |
| raw/C/whole/kl | 16 | -4.650095434044488e-06 | [-1.2338123542576796e-05, 2.197634466938325e-06] | [-1.513314866770088e-05, 4.6114712858979826e-06] | [] | COMPLETE |
| raw/I/head/pq | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| raw/I/head/visqol | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| raw/I/head/mel_ssim | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| raw/I/head/kl | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| raw/I/tail/pq | 16 | 0.0037097036838531494 | [-0.0042728625237941735, 0.012225166708230971] | [-0.006751769036054611, 0.015546824038028708] | [] | COMPLETE |
| raw/I/tail/visqol | 16 | -0.0030443956249998905 | [-0.008380624749999788, 0.0016684718437498993] | [-0.010308535624999763, 0.003103001507812561] | [] | COMPLETE |
| raw/I/tail/mel_ssim | 16 | -0.0007836674682209811 | [-0.0019010674039977623, -6.836908368855932e-05] | [-0.002393066257647584, 4.369284424595869e-05] | [] | COMPLETE |
| raw/I/tail/kl | 16 | 1.5797937521710992e-05 | [-2.73266796284588e-06, 4.367967703728936e-05] | [-6.3107797359407415e-06, 5.5714488098601564e-05] | [] | COMPLETE |
| raw/I/whole/pq | 16 | 0.0012954175472259521 | [-0.0013774648308753966, 0.004126264899969099] | [-0.0021906420588493347, 0.005244936794042581] | [] | COMPLETE |
| raw/I/whole/visqol | 16 | -0.00034826895833345306 | [-0.0015128559479166566, 0.0006180589531248349] | [-0.00198956237760421, 0.0009116773046873002] | [] | COMPLETE |
| raw/I/whole/mel_ssim | 16 | -0.00021822255882285313 | [-0.00044000008416972324, -3.962898910385982e-05] | [-0.0005308823117820936, 9.184564654086299e-06] | [] | COMPLETE |
| raw/I/whole/kl | 16 | 1.0260686394758523e-05 | [-5.812889867229385e-08, 2.9151386115700006e-05] | [-6.370075425365939e-07, 3.799416122092225e-05] | [] | COMPLETE |
| aligned/P/head/pq | 16 | -0.0016827583312988281 | [-0.0048940181732177734, 0.0] | [-0.006422519683837891, 0.0] | [] | COMPLETE |
| aligned/P/head/visqol | 16 | -1.3253124999973442e-05 | [-3.7119999999946085e-05, 0.0] | [-4.7733749999945285e-05, 0.0] | [] | COMPLETE |
| aligned/P/head/mel_ssim | 16 | -2.2719524367387223e-06 | [-7.928522935601867e-06, 1.1126656253857004e-06] | [-1.0571363914135823e-05, 1.4835541671809338e-06] | [] | COMPLETE |
| aligned/P/head/kl | 16 | 1.7113052308559418e-07 | [0.0, 5.087640602141619e-07] | [0.0, 6.752670742571354e-07] | [] | COMPLETE |
| aligned/P/tail/pq | 16 | -0.001156046986579895 | [-0.059200477600097653, 0.04625016115605829] | [-0.08224324751645326, 0.05727613493800162] | [] | COMPLETE |
| aligned/P/tail/visqol | 16 | 0.004397283125000012 | [-0.00854755152343754, 0.016637710265625046] | [-0.012940509832031275, 0.020296192660156257] | [] | COMPLETE |
| aligned/P/tail/mel_ssim | 16 | 0.00017640576555005144 | [-0.006957197444259666, 0.006312341093939856] | [-0.009480895829587341, 0.007982839542575238] | [] | COMPLETE |
| aligned/P/tail/kl | 16 | -0.00013910944471717812 | [-0.00024130639167196932, -4.490251649258427e-05] | [-0.00027816884989988465, -1.6225730723817895e-05] | [] | COMPLETE |
| aligned/P/whole/pq | 16 | 0.0006986856460571289 | [-0.019381434470415116, 0.017768971249461165] | [-0.026891933754086494, 0.022285860404372214] | [] | COMPLETE |
| aligned/P/whole/visqol | 16 | 0.0004001915624998881 | [-0.004436153627604272, 0.00501719647916645] | [-0.006109097701822974, 0.006391456307291393] | [] | COMPLETE |
| aligned/P/whole/mel_ssim | 16 | 0.0001079119178293321 | [-0.0019922303634287352, 0.001959420744501549] | [-0.002766925737951019, 0.002481598693142461] | [] | COMPLETE |
| aligned/P/whole/kl | 16 | -2.5370864022988826e-05 | [-6.486239981313701e-05, 9.659138595452526e-06] | [-8.264089851763856e-05, 1.8873254634854662e-05] | [] | COMPLETE |
| aligned/C/head/pq | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| aligned/C/head/visqol | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| aligned/C/head/mel_ssim | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| aligned/C/head/kl | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| aligned/C/tail/pq | 16 | 0.010456815361976624 | [0.00020235329866409327, 0.02389180660247802] | [-0.00155852809548378, 0.029371500760316846] | [] | COMPLETE |
| aligned/C/tail/visqol | 16 | -0.0006113231250000073 | [-0.0029409351093749375, 0.0016396970390625233] | [-0.0038109051054687443, 0.002419646484374995] | [] | COMPLETE |
| aligned/C/tail/mel_ssim | 16 | 0.0003976587654874533 | [-0.0017592172207790584, 0.002555840749337492] | [-0.002637499920139767, 0.0033391658354621173] | [] | COMPLETE |
| aligned/C/tail/kl | 16 | 2.2318778064800426e-05 | [-6.707335433020489e-06, 5.696947328033275e-05] | [-1.3984175348014105e-05, 6.9356672156573e-05] | [] | COMPLETE |
| aligned/C/whole/pq | 16 | 0.003375530242919922 | [-4.5365095138549745e-05, 0.007859015092253683] | [-0.0006005343049764634, 0.00971852913498878] | [] | COMPLETE |
| aligned/C/whole/visqol | 16 | -8.827781250005107e-05 | [-0.0007950747421875574, 0.0005718126119791798] | [-0.0010653143229166053, 0.0008249508606770062] | [] | COMPLETE |
| aligned/C/whole/mel_ssim | 16 | 0.0002580809712756961 | [-0.00044449393511477073, 0.0010152217183446298] | [-0.0006924587458983828, 0.0012812890672691173] | [] | COMPLETE |
| aligned/C/whole/kl | 16 | -4.2173433030257e-06 | [-1.2078098006895743e-05, 2.851805447789957e-06] | [-1.4896261086505547e-05, 5.166962819203011e-06] | [] | COMPLETE |
| aligned/I/head/pq | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| aligned/I/head/visqol | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| aligned/I/head/mel_ssim | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| aligned/I/head/kl | 16 | 0.0 | [0.0, 0.0] | [0.0, 0.0] | [] | COMPLETE |
| aligned/I/tail/pq | 16 | 0.0024136602878570557 | [-0.005818809568881989, 0.011375330388545985] | [-0.00842243805527687, 0.014760755747556661] | [] | COMPLETE |
| aligned/I/tail/visqol | 16 | -0.002918447499999921 | [-0.008176022843749884, 0.0017422660625001061] | [-0.01006085637499985, 0.0031030971562500866] | [] | COMPLETE |
| aligned/I/tail/mel_ssim | 16 | -0.0007834626006013451 | [-0.001900640995887115, -6.833556330251595e-05] | [-0.0023928282167464164, 4.3816679277554814e-05] | [] | COMPLETE |
| aligned/I/tail/kl | 16 | 1.575960050104186e-05 | [-2.744873381743672e-06, 4.364147498563397e-05] | [-6.362793556036195e-06, 5.571799092649597e-05] | [] | COMPLETE |
| aligned/I/whole/pq | 16 | 0.0010683536529541016 | [-0.0015779778361320496, 0.003938200324773789] | [-0.0024183399975299833, 0.005107865855097767] | [] | COMPLETE |
| aligned/I/whole/visqol | 16 | -0.0005091852083335124 | [-0.0017214118020831219, 0.0005404311250000063] | [-0.002181608518229105, 0.0008430138541662682] | [] | COMPLETE |
| aligned/I/whole/mel_ssim | 16 | -0.0002185331590753778 | [-0.0004403662287573693, -4.004459298932803e-05] | [-0.0005312775835917525, 9.261139664110746e-06] | [] | COMPLETE |
| aligned/I/whole/kl | 16 | 1.0301977454219013e-05 | [-2.6604629965731836e-08, 2.919225034929695e-05] | [-6.148634838609723e-07, 3.8026695347070916e-05] | [] | COMPLETE |

## h4 / fad

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| raw/Z0 | 16 | 4.549943507148324e-05 | [-0.0015479108518367992, 0.0016482197504136163] | NA | [] | COMPLETE |
| raw/R1 | 16 | -0.0003120098775987179 | [-0.007294441605785756, 0.009141205371195409] | NA | [] | COMPLETE |
| raw/R0 | 16 | -0.0013650178927075984 | [-0.008014103686363681, 0.00839360070558977] | NA | [] | COMPLETE |
| aligned/Z0 | 16 | -0.00022139967092660306 | [-0.0019391043932619617, 0.001475655148740501] | NA | [] | COMPLETE |
| aligned/R1 | 16 | -0.0013093004576745781 | [-0.008244393469562652, 0.008404854650116297] | NA | [] | COMPLETE |
| aligned/R0 | 16 | -0.0016153856011191237 | [-0.008450985812052798, 0.008492467517725874] | NA | [] | COMPLETE |

## h4 / whole_tradeoffs

| Trường trong result | n | Mean | CI95 | CI adjusted | Missing IDs | Trạng thái |
|---|---:|---:|---|---|---|---|
| raw/Z0/pq | 16 | 0.0027691125869750977 | [-0.0008911333978176117, 0.007474445551633832] | [-0.001553923264145851, 0.009204806387424458] | [] | COMPLETE |
| raw/Z0/visqol | 16 | 0.0001586081250001259 | [-0.0007770254635415626, 0.001078361692708421] | [-0.0011180599270832591, 0.0014147864374999151] | [] | COMPLETE |
| raw/Z0/mel_ssim | 16 | 0.00036946765544165067 | [-0.0002704523025939553, 0.0011069475901974598] | [-0.00047783596649918024, 0.0013478141381221965] | [] | COMPLETE |
| raw/Z0/kl | 16 | -9.780438631423749e-06 | [-2.5839740328592597e-05, 1.5816233826626537e-06] | [-3.2457933366458745e-05, 3.963763242609271e-06] | [] | COMPLETE |
| raw/R1/pq | 16 | 0.0012498795986175537 | [-0.013211593776941298, 0.014313637465238567] | [-0.018429021537303924, 0.017855962365865705] | [] | COMPLETE |
| raw/R1/visqol | 16 | 0.0008919054166666163 | [-0.004177666145833414, 0.0056379970364582215] | [-0.005933789041666638, 0.0070124391614582145] | [] | COMPLETE |
| raw/R1/mel_ssim | 16 | 0.00020316743960963057 | [-0.0018516739429356292, 0.0019941215117411453] | [-0.002605258156512717, 0.002525152221723073] | [] | COMPLETE |
| raw/R1/kl | 16 | -3.099652167293243e-05 | [-7.831796701793792e-05, 7.918936353235034e-06] | [-9.979915657822857e-05, 1.7633380684856006e-05] | [] | COMPLETE |
| raw/R0/pq | 16 | 0.0053144097328186035 | [-0.010056373476982116, 0.020797419548034667] | [-0.01562878452241421, 0.02596987821161743] | [] | COMPLETE |
| raw/R0/visqol | 16 | 0.0007022445833332891 | [-0.0042286428020832665, 0.005374432760416607] | [-0.005960538880208245, 0.0067802606588541325] | [] | COMPLETE |
| raw/R0/mel_ssim | 16 | 0.0003544125362284281 | [-0.002183505086370848, 0.0027049084067893754] | [-0.003110417019492474, 0.003443820779862883] | [] | COMPLETE |
| raw/R0/kl | 16 | -3.0516273909597658e-05 | [-7.528305177402217e-05, 7.5643171385308955e-06] | [-9.549264668748947e-05, 1.7019623510350248e-05] | [] | COMPLETE |
| aligned/Z0/pq | 16 | 0.002841353416442871 | [-0.0008204683661460876, 0.007530265301465988] | [-0.0014948699623346328, 0.009309110417962072] | [] | COMPLETE |
| aligned/Z0/visqol | 16 | 0.00016631479166670515 | [-0.0007689685104165177, 0.0010820714322916] | [-0.001112267606770734, 0.0014189841536457156] | [] | COMPLETE |
| aligned/Z0/mel_ssim | 16 | 0.000367347550813385 | [-0.00027277999663123697, 0.001104920364043231] | [-0.00048135576041316434, 0.0013470317852895845] | [] | COMPLETE |
| aligned/Z0/kl | 16 | -9.368332030135207e-06 | [-2.5471587332503986e-05, 2.1219356767687703e-06] | [-3.210070262866793e-05, 4.568665190163274e-06] | [] | COMPLETE |
| aligned/R1/pq | 16 | 0.00016450881958007812 | [-0.01981738582253456, 0.01687986105680465] | [-0.0268586702644825, 0.021591378375887867] | [] | COMPLETE |
| aligned/R1/visqol | 16 | 0.0006547841666666443 | [-0.00440816522916668, 0.005451077598958108] | [-0.00627899751562501, 0.006796580065104217] | [] | COMPLETE |
| aligned/R1/mel_ssim | 16 | 0.000217178497367021 | [-0.0018416225526567786, 0.0020128706753701903] | [-0.0025947277662184145, 0.002552080734554069] | [] | COMPLETE |
| aligned/R1/kl | 16 | -3.052185275009833e-05 | [-7.791087618898018e-05, 8.421627353527566e-06] | [-9.977914896808215e-05, 1.820218685679719e-05] | [] | COMPLETE |
| aligned/R0/pq | 16 | 0.004074215888977051 | [-0.01649457812309265, 0.02277700304985046] | [-0.024609864875674247, 0.027910649403929687] | [] | COMPLETE |
| aligned/R0/visqol | 16 | 0.000311913749999837 | [-0.004680533651041687, 0.005155273557291561] | [-0.006422685716146083, 0.00657677439583313] | [] | COMPLETE |
| aligned/R0/mel_ssim | 16 | 0.0003659928891050282 | [-0.0021826641510749576, 0.0027138203628260206] | [-0.0030966433948471854, 0.0034497366696021113] | [] | COMPLETE |
| aligned/R0/kl | 16 | -2.9588207326014526e-05 | [-7.439316805175622e-05, 8.956352712630157e-06] | [-9.514802011381107e-05, 1.8723343168858236e-05] | [] | COMPLETE |

## h4 / runtime_records

```json
[
  {
    "source_id": "1430325",
    "arms": {
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.1540251523256302,
          "peak": 1.1555070877075195,
          "clamp_hits": 46,
          "over_range": 46,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "b09d25d4e9010e81cd5233f56ffcee5d513b0894f3d72d6f7ce3b69dbde5035d",
        "compute_s": 7.092086491000032,
        "pipeline_s_including_export": 7.268835583999987,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "24d3333b57194f8089b69997ad8f3853"
      },
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.27548739314079285,
          "peak": 1.318282961845398,
          "clamp_hits": 285,
          "over_range": 285,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "b09d25d4e9010e81cd5233f56ffcee5d513b0894f3d72d6f7ce3b69dbde5035d",
        "compute_s": 6.580688294000026,
        "pipeline_s_including_export": 6.746673670000007,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "2280dad79d8e42de9846d055a558b4cd"
      },
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.27416637539863586,
          "peak": 1.3131036758422852,
          "clamp_hits": 267,
          "over_range": 267,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "b09d25d4e9010e81cd5233f56ffcee5d513b0894f3d72d6f7ce3b69dbde5035d",
        "compute_s": 6.662516448000019,
        "pipeline_s_including_export": 6.77840065800001,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "74b8741daaee4296bb519b5c8800f9a4"
      }
    }
  },
  {
    "source_id": "1622914",
    "arms": {
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.09417944401502609,
          "peak": 0.5551051497459412,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "1f38c8252e652ad69e2f33d83932a497e4a4a42369dd0229aff794fc36f71a49",
        "compute_s": 7.0591388569999935,
        "pipeline_s_including_export": 7.265425912000012,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "6f53ae6d80204fdeabd18fe774b4b2d4"
      },
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.09572756290435791,
          "peak": 0.5641953945159912,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "1f38c8252e652ad69e2f33d83932a497e4a4a42369dd0229aff794fc36f71a49",
        "compute_s": 6.513723626000001,
        "pipeline_s_including_export": 6.703277803999981,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "e747f0455d204ed8a6e95ca76fc80c8a"
      },
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.054812896996736526,
          "peak": 0.5587964057922363,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "1f38c8252e652ad69e2f33d83932a497e4a4a42369dd0229aff794fc36f71a49",
        "compute_s": 6.521562879999976,
        "pipeline_s_including_export": 6.643525293999971,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "e41641d81fca4cd5a28d3c05be177b71"
      }
    }
  },
  {
    "source_id": "890569",
    "arms": {
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.13104239106178284,
          "peak": 0.800349235534668,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "866cfdc5ab451dc3f551898f356eacb32fee4d2f26d645fd4d94864d67717ff3",
        "compute_s": 7.246477598000013,
        "pipeline_s_including_export": 7.374613162000003,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "d53b2f4d522849b79facec77b7821d7f"
      },
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.07655905187129974,
          "peak": 0.8555359840393066,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "866cfdc5ab451dc3f551898f356eacb32fee4d2f26d645fd4d94864d67717ff3",
        "compute_s": 6.798185641000032,
        "pipeline_s_including_export": 6.923264409000012,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "f0a8e8c26e0a428f9311fe470967fd74"
      },
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.1143462061882019,
          "peak": 0.704034686088562,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "866cfdc5ab451dc3f551898f356eacb32fee4d2f26d645fd4d94864d67717ff3",
        "compute_s": 7.0279956389999825,
        "pipeline_s_including_export": 7.153116631999978,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "816358fd355442ec9ca681477240c35e"
      }
    }
  },
  {
    "source_id": "1718641",
    "arms": {
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.14087867736816406,
          "peak": 1.2024338245391846,
          "clamp_hits": 306,
          "over_range": 306,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "29819dcb988d2408676aac3912d0f9fe94fa376168c7e84699fbbe27b01e003a",
        "compute_s": 7.07931822300003,
        "pipeline_s_including_export": 7.2242454280000175,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "b0ed7129915d43c692bcb4b3f30eece4"
      },
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.28296393156051636,
          "peak": 1.3248381614685059,
          "clamp_hits": 1683,
          "over_range": 1683,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "29819dcb988d2408676aac3912d0f9fe94fa376168c7e84699fbbe27b01e003a",
        "compute_s": 6.751255909000008,
        "pipeline_s_including_export": 6.873916375000022,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "3d6bc2b8962c421ca372d90b50e206de"
      },
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.2645412087440491,
          "peak": 1.2852720022201538,
          "clamp_hits": 983,
          "over_range": 983,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "29819dcb988d2408676aac3912d0f9fe94fa376168c7e84699fbbe27b01e003a",
        "compute_s": 6.885239911000042,
        "pipeline_s_including_export": 7.012128856000004,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "b8b79fd6673048798b692095599d6e2f"
      }
    }
  },
  {
    "source_id": "2063159",
    "arms": {
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.13851310312747955,
          "peak": 0.9052616357803345,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "56977a9ecd9dcdecfdf6d22355e3ea7f0b0f06ec313280acd17812c2cbc7a222",
        "compute_s": 7.667553312999985,
        "pipeline_s_including_export": 7.797652863999986,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "06f14ed4c0324124ac2d7662cc4b0e10"
      },
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.1361892819404602,
          "peak": 0.8936499357223511,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "56977a9ecd9dcdecfdf6d22355e3ea7f0b0f06ec313280acd17812c2cbc7a222",
        "compute_s": 7.240393353000002,
        "pipeline_s_including_export": 7.370520838999994,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "8e7970da8190408eb4dceecdef79b634"
      },
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.08407049626111984,
          "peak": 0.9527108669281006,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "56977a9ecd9dcdecfdf6d22355e3ea7f0b0f06ec313280acd17812c2cbc7a222",
        "compute_s": 7.29080159199998,
        "pipeline_s_including_export": 7.412565174000008,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "a34fac9ff524408797a5bbce4a57da62"
      }
    }
  },
  {
    "source_id": "1342380",
    "arms": {
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.25832322239875793,
          "peak": 1.6676609516143799,
          "clamp_hits": 2112,
          "over_range": 2112,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "009ee8dca29e972147a93593c8ed357b1523d0c4ee676062c07a942a408a97b5",
        "compute_s": 7.5625784250000265,
        "pipeline_s_including_export": 7.692652772000031,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "4bd4f8de2b4e4b6dbb748bd87be2dbf7"
      },
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.2045014351606369,
          "peak": 1.6431909799575806,
          "clamp_hits": 4272,
          "over_range": 4272,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "009ee8dca29e972147a93593c8ed357b1523d0c4ee676062c07a942a408a97b5",
        "compute_s": 7.067136912999956,
        "pipeline_s_including_export": 7.194358276000003,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "ae9aa3be7c294a3aa06f552cfe82e741"
      },
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.2919819951057434,
          "peak": 1.8162779808044434,
          "clamp_hits": 6109,
          "over_range": 6109,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "009ee8dca29e972147a93593c8ed357b1523d0c4ee676062c07a942a408a97b5",
        "compute_s": 7.287190580000015,
        "pipeline_s_including_export": 7.417033981999964,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "ec4ef76e1cb94f639b9ec4dc5220a30c"
      }
    }
  },
  {
    "source_id": "1341421",
    "arms": {
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.06833178550004959,
          "peak": 0.5200005769729614,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "43e8ae8c28cba3b2f5e2a380409395bffc8234f2d91280de28744228e7d98750",
        "compute_s": 8.127841171,
        "pipeline_s_including_export": 8.258472589999997,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "03e9d10616c64d48beac3d41b3a9c036"
      },
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.14502638578414917,
          "peak": 0.6400433778762817,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "43e8ae8c28cba3b2f5e2a380409395bffc8234f2d91280de28744228e7d98750",
        "compute_s": 7.911372663000009,
        "pipeline_s_including_export": 8.036672005000014,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "54d19289770544c1a2ea6bcc47aed1f8"
      },
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.1248214989900589,
          "peak": 0.5525341629981995,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "43e8ae8c28cba3b2f5e2a380409395bffc8234f2d91280de28744228e7d98750",
        "compute_s": 8.097673144999987,
        "pipeline_s_including_export": 8.249926941000012,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "3097c2fff0bf4585a0bbaff8a6d37eea"
      }
    }
  },
  {
    "source_id": "1238649",
    "arms": {
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.13074180483818054,
          "peak": 0.9121682643890381,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "eb0726c0794b887ad430ba63ff931e86c081829cd7bd0282ebc535c984ea01e0",
        "compute_s": 8.050703107999993,
        "pipeline_s_including_export": 8.182248954999977,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "ccaf57124c164bc6a047350347342dc0"
      },
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.16202817857265472,
          "peak": 1.0848726034164429,
          "clamp_hits": 13,
          "over_range": 13,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "eb0726c0794b887ad430ba63ff931e86c081829cd7bd0282ebc535c984ea01e0",
        "compute_s": 7.700536811000006,
        "pipeline_s_including_export": 7.830043954000018,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "88fa3bf5f2ff40a3ac1c911143ce464d"
      },
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.06316809356212616,
          "peak": 0.69023197889328,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "eb0726c0794b887ad430ba63ff931e86c081829cd7bd0282ebc535c984ea01e0",
        "compute_s": 7.597072439000044,
        "pipeline_s_including_export": 7.7232660300000475,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "d351296c1baa45f89389080c222a5abf"
      }
    }
  },
  {
    "source_id": "2036622",
    "arms": {
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.1689606010913849,
          "peak": 0.816499650478363,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "76b4e7ed245a42c6cf7ef8b80e683f34d477bfcfb763646fd24319db4861ee40",
        "compute_s": 8.69578809699999,
        "pipeline_s_including_export": 8.834881819999964,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "07e38e94927a4655b695d112b1e19195"
      },
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.11361539363861084,
          "peak": 0.9067685008049011,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "76b4e7ed245a42c6cf7ef8b80e683f34d477bfcfb763646fd24319db4861ee40",
        "compute_s": 7.684349236999992,
        "pipeline_s_including_export": 7.818609317999972,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "8d6c003e03cb4b4e931df2e6a859b709"
      },
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.16300086677074432,
          "peak": 0.7898234724998474,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "76b4e7ed245a42c6cf7ef8b80e683f34d477bfcfb763646fd24319db4861ee40",
        "compute_s": 7.608715490000009,
        "pipeline_s_including_export": 7.738759612000024,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "cd16cbc133e8428a94bae7edf936f4f6"
      }
    }
  },
  {
    "source_id": "1470877",
    "arms": {
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.029501140117645264,
          "peak": 0.3910497725009918,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "905de39d13efcbbb1a0907d305d4a1f444b21f94caae10d0d70f5666ba5d2843",
        "compute_s": 7.918762935000018,
        "pipeline_s_including_export": 8.05754225000004,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "6d5abccbea1445fab8ca19b1f7cad6d3"
      },
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.04629853740334511,
          "peak": 0.3764374852180481,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "905de39d13efcbbb1a0907d305d4a1f444b21f94caae10d0d70f5666ba5d2843",
        "compute_s": 7.293917136999994,
        "pipeline_s_including_export": 7.433897386000012,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "d1846d2b0b284a7fa71591f49cbe2615"
      },
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.046611253172159195,
          "peak": 0.37882864475250244,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "905de39d13efcbbb1a0907d305d4a1f444b21f94caae10d0d70f5666ba5d2843",
        "compute_s": 7.1908375940000155,
        "pipeline_s_including_export": 7.334216169999991,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "4fcae1e19c0549f5921e01f8072baf48"
      }
    }
  },
  {
    "source_id": "1919656",
    "arms": {
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.33194032311439514,
          "peak": 1.2612558603286743,
          "clamp_hits": 527,
          "over_range": 527,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "eb9a3a5e047e07bebb5e42eab9f29bce842c8573b5f3eb27ece7c90f061bb1b7",
        "compute_s": 8.119771264000008,
        "pipeline_s_including_export": 8.248128242999996,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "9ac6d621a6a64e68a4f435044ad4a09e"
      },
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.31194162368774414,
          "peak": 1.2333016395568848,
          "clamp_hits": 198,
          "over_range": 198,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "eb9a3a5e047e07bebb5e42eab9f29bce842c8573b5f3eb27ece7c90f061bb1b7",
        "compute_s": 7.552481001999979,
        "pipeline_s_including_export": 7.684486339999978,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "f0ca125bc5a740ec8219a51c1d74b452"
      },
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.21491944789886475,
          "peak": 1.3612457513809204,
          "clamp_hits": 832,
          "over_range": 832,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "eb9a3a5e047e07bebb5e42eab9f29bce842c8573b5f3eb27ece7c90f061bb1b7",
        "compute_s": 7.482502132999969,
        "pipeline_s_including_export": 7.619647466999993,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "d7fc435bccf341f19deb41738e97db25"
      }
    }
  },
  {
    "source_id": "1885277",
    "arms": {
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.1387362778186798,
          "peak": 0.6660447120666504,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "4ae9c7521672d6846294a7c6dc1fe15487160726005f55f3bcb05101042ae0aa",
        "compute_s": 7.714735162000011,
        "pipeline_s_including_export": 7.849070999999981,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "f1810c81800b4deebabd6814e3661558"
      },
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.06818380206823349,
          "peak": 0.5532487034797668,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "4ae9c7521672d6846294a7c6dc1fe15487160726005f55f3bcb05101042ae0aa",
        "compute_s": 7.122849127999984,
        "pipeline_s_including_export": 7.256028843999957,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "0079e6f3baef4589ac5a5842cf90d1f7"
      },
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.14000415802001953,
          "peak": 0.671886682510376,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "4ae9c7521672d6846294a7c6dc1fe15487160726005f55f3bcb05101042ae0aa",
        "compute_s": 7.247128965000002,
        "pipeline_s_including_export": 7.383280065000008,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "a946cb22411a4b3ebf7032d3d680a9b8"
      }
    }
  },
  {
    "source_id": "2026464",
    "arms": {
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.0764763280749321,
          "peak": 0.8782728910446167,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "a9c2471175fbcaed04cdee52f54f69116ab1a97972109ba87e27347fb1acdf06",
        "compute_s": 8.155527286000051,
        "pipeline_s_including_export": 8.293605834999994,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "cb998157ee8e4faa8466adec70260ec8"
      },
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.10592453181743622,
          "peak": 0.6042207479476929,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "a9c2471175fbcaed04cdee52f54f69116ab1a97972109ba87e27347fb1acdf06",
        "compute_s": 7.783414476000075,
        "pipeline_s_including_export": 7.925855605000038,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "2ccb689c2079410fab06dbf1d736dc5d"
      },
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.1066972017288208,
          "peak": 0.609919011592865,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "a9c2471175fbcaed04cdee52f54f69116ab1a97972109ba87e27347fb1acdf06",
        "compute_s": 7.851355022000007,
        "pipeline_s_including_export": 7.986484760000053,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "51b23ea3430e483b872b5b5cad0bd3b0"
      }
    }
  },
  {
    "source_id": "1355330",
    "arms": {
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.17544429004192352,
          "peak": 1.0539498329162598,
          "clamp_hits": 12,
          "over_range": 12,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "14c44f91ddcced3ad3d2a22d4dcb2d6d17daf587043cc9d356f64df6fd360ef0",
        "compute_s": 7.852479673999994,
        "pipeline_s_including_export": 7.974786884000025,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "0f39934101c84a889674e27dde541828"
      },
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.18256282806396484,
          "peak": 1.0723662376403809,
          "clamp_hits": 16,
          "over_range": 16,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "14c44f91ddcced3ad3d2a22d4dcb2d6d17daf587043cc9d356f64df6fd360ef0",
        "compute_s": 7.3808327039999995,
        "pipeline_s_including_export": 7.501872806999927,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "9ba6db3f094d443fa89b3466eeb65966"
      },
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.06578467041254044,
          "peak": 0.8055253028869629,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "14c44f91ddcced3ad3d2a22d4dcb2d6d17daf587043cc9d356f64df6fd360ef0",
        "compute_s": 7.271086738999998,
        "pipeline_s_including_export": 7.4126324619999195,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "bcc43f3498704296bf9edee490f883cd"
      }
    }
  },
  {
    "source_id": "1808120",
    "arms": {
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.038469668477773666,
          "peak": 0.23962965607643127,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "e0974e8a20e9aad3295d1e9285f63afbcd083d28ee4fe91ceed24a8d7469c5ac",
        "compute_s": 8.364662049000003,
        "pipeline_s_including_export": 8.507319488999997,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "06ece98e0e044e76b0b24dad8a4fa000"
      },
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.01632378064095974,
          "peak": 0.1954713612794876,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "e0974e8a20e9aad3295d1e9285f63afbcd083d28ee4fe91ceed24a8d7469c5ac",
        "compute_s": 7.594852888999981,
        "pipeline_s_including_export": 7.742386440999894,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "1ff4439bc0874d66bce8a735d48d9376"
      },
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.04383125901222229,
          "peak": 0.2540118396282196,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "e0974e8a20e9aad3295d1e9285f63afbcd083d28ee4fe91ceed24a8d7469c5ac",
        "compute_s": 7.722844022999993,
        "pipeline_s_including_export": 7.860133063000035,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "9f02be691b124c239728d96375a0941b"
      }
    }
  },
  {
    "source_id": "1307788",
    "arms": {
      "Z0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.08168312907218933,
          "peak": 0.7564694881439209,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "zero",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "5a16555ea366af224df2c7e937d5065818491ff7b3572159b4bfbaa6ae658243",
        "compute_s": 7.879717095999922,
        "pipeline_s_including_export": 8.011908319999975,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "9e64639bcf1345d3a78f990bcbc45b9a"
      },
      "R1": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.17592334747314453,
          "peak": 0.9493911266326904,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": true,
        "reused_first_chunk_sha256": "5a16555ea366af224df2c7e937d5065818491ff7b3572159b4bfbaa6ae658243",
        "compute_s": 7.374846838999929,
        "pipeline_s_including_export": 7.5051911959999416,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "791fd0bb1e2c49ba8db8f37b5f641a3f"
      },
      "R0": {
        "config": {
          "mode": "CUSTOM",
          "persistent": true,
          "two_gpu": true,
          "vae_fp16": false,
          "amp": false,
          "skip_redundant": false,
          "stitch": "official",
          "save_chunks": false,
          "steps": 10,
          "solver": "Euler",
          "guidance": 1.0,
          "seed": 0,
          "prompt_mode": "given",
          "vae_mode": "mode",
          "input_gain": "none",
          "clamp": true,
          "vae_batch_size": 10
        },
        "starts": [
          0,
          882000
        ],
        "model_calls": 1,
        "new_first_chunk_calls": 0,
        "final_chunk_preclamp": {
          "shape": [
            1,
            2,
            1320960
          ],
          "dtype": "torch.float32",
          "samples": 1320960,
          "rms": 0.18376091122627258,
          "peak": 0.9783170223236084,
          "clamp_hits": 0,
          "over_range": 0,
          "nonfinite": 0
        },
        "input_frames": 1323000,
        "output_frames": 1323000,
        "common_frames": 1320960,
        "padding": "periodic_reflect",
        "carry_enabled": false,
        "reused_first_chunk_sha256": "5a16555ea366af224df2c7e937d5065818491ff7b3572159b4bfbaa6ae658243",
        "compute_s": 7.357827006999969,
        "pipeline_s_including_export": 7.494637022000006,
        "timing_scope": "New final chunk only; reused first chunk and common carry setup excluded",
        "run_id": "df9dc77f7a9c401bbf2b8d071e486b7d"
      }
    }
  }
]
```

## h4 / limitations

```json
[
  "Reused TRAIN16; not independent confirmation",
  "Fixed nominal-clock factorial, not PR5 comparison",
  "Bootstrap Bonferroni sensitivity is not finite-sample exact FWER",
  "Sensitivity does not fully mediate K1+ or establish perceptual causality",
  "Runtime covers new final chunks only; no baseline speedup comparison",
  "Whole FAD16 remains biased and descriptive; no cell selection or WIN"
]
```

## missing.json từ worker

```json
[]
```

H4 chỉ sensitivity có điều kiện pad×carry. Không WIN, cell selection, baseline speedup hoặc phân rã toàn bộ hiệu ứng K1+.
