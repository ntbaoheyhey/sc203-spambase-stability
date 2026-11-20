import json,random,platform,time
from pathlib import Path
start=time.monotonic()
assert Path.cwd().parts[:3]==("/","kaggle","working")
ids=['1430325', '1622914', '890569', '1718641', '2063159', '1342380', '1341421', '1238649', '2036622', '1470877', '1919656', '1885277', '2026464', '1355330', '1808120', '1307788', '2018903', '1222140', '1940114', '1615734', '1873277', '1518890', '1359873', '93009', '1360511', '2200642', '1458750', '2135331', '900238', '1354142', '2222151', '1331179', '2067206', '2130949', '1273825', '1164046', '1921068', '1510131', '2144033', '1208446', '1366096', '2128564', '1238291', '1322555', '2125022', '1544188', '1879171', '1755301', '1934936', '1795052', '1391919', '1918052', '1550476', '1982435', '1264414', '1907096', '1134470', '2131469', '1277444', '1444970', '1706333', '1934713', '1997785', '1716283']
assert len(ids)==64 and len(set(ids))==64
sample=random.Random(20263203).sample(ids,8)
out=Path("c3-v3-sample");out.mkdir(exist_ok=True)
result={"status":"COMPLETE_C3_V3_SELECTION","source_ids":sample,"seed":20263203,
        "algorithm":"Python random.Random.sample, without replacement, original cohort order",
        "python":platform.python_version(),"cohort_sha256":"9d3f103ecf3c5483a815f728be2b53c802c346d56dacec86cf2c4321991765fb",
        "score_values_read":0,"wall_s":time.monotonic()-start}
(out/"result.json").write_text(json.dumps(result,indent=2)+"\n")
print(json.dumps({"status":result["status"],"n":len(sample)}))
