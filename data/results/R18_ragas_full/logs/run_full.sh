#!/usr/bin/env bash
set -euo pipefail
cd /root/autodl-tmp/rag_prototype
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
source ~/.api_keys
PY=/root/autodl-tmp/rag_prototype/ragas_env/bin/python
RF=data/results/R14_main/run1/comparison_run1.json
AB=data/results/R14_main/run1/ablation_b_20261010_115319.json
REF=data/results/R13_queryset_finalize/20261009T092935Z/reference_contexts.json
OUT=data/results/R18_ragas_full
step(){ echo "=== [$(date '+%F %T')] START $1"; }
done_(){ echo "=== [$(date '+%F %T')] END $1 rc=0"; }
step a; $PY 10_ragas_eval.py --result-file $RF --out-dir $OUT/main --n 0 --tolerant; done_ a
step guard_a
$PY - <<'PYEOF'
import json, glob, sys
fs = glob.glob("data/results/R18_ragas_full/main/ragas_qwenmax_116q_*.json")
fs = [f for f in fs if not f.endswith("_traces.json")]
assert len(fs) == 1, fs
m = json.load(open(fs[0]))
bad = []
for s, v in m["summary"].items():
    for k, n in v["n_failed"].items():
        print("NULLCOUNT", s, k, n)
        if s == "SystemA_PureLLM" and k == "faithfulness":
            continue
        if n > 5:
            bad.append((s, k, n))
if bad:
    print("GUARD_FAIL", bad); sys.exit(4)
print("GUARD_OK a")
PYEOF
done_ guard_a
step b; $PY 14_context_metrics.py --result-file $RF --references $REF --out-dir $OUT/context --n 0 --tolerant; done_ b
step guard_b
$PY - <<'PYEOF'
import json, glob, sys
fs = glob.glob("data/results/R18_ragas_full/context/context_metrics_*.json")
fs = [f for f in fs if not f.endswith("_traces.json")]
assert len(fs) == 1, fs
c = json.load(open(fs[0]))
bad = []
for s, pq in c["per_question"].items():
    n = sum(1 for q in pq.values() if q.get("context_precision") is None)
    print("NULLCOUNT", s, "context_precision", n, "of", len(pq))
    if n > 5:
        bad.append((s, n))
if bad:
    print("GUARD_FAIL", bad); sys.exit(4)
print("GUARD_OK b")
PYEOF
done_ guard_b
step c; $PY 14_context_metrics.py --result-file $AB --references $REF --out-dir $OUT/ablation_recall --n 0 --systems SystemC_ForecastRAG,SystemC_CA_ForecastRAG --metrics recall; done_ c
T=$(ls $OUT/main/ragas_qwenmax_116q_*_traces.json); [ "$(echo "$T" | wc -l)" -eq 1 ] || { echo "traces 文件数不为 1"; exit 3; }
step d; $PY 18_data_claim_faith.py --traces "$T" --result-file $RF --out-dir $OUT/data_claim; done_ d
echo "=== ALL DONE"
