# Machine scope decision

Machine is excluded from the labeled main reproduction under the core-scope option. The paper gives 209 instances, seven dimensions and eight classes, but no target vector or class-construction rule. UCI Computer Hardware is a regression dataset. The [recorded decision](../results/machine_reconstruction/scope_decision_20261210/decision.json) and [scope configuration](../configs/reproduction_scope.json) retain the primary-source investigation.

All 28 eligible main cases are evaluated: 28/32 originally planned cases, or 87.5%, across seven datasets. Four unevaluated Machine entries stay visible. No additional Machine notebook run or search over label thresholds is required. Exact reproduction can reopen if the original targets or an explicit author mapping become available.

## Separate PRP hypothesis

UCI lists eight PRP intervals with counts 31/121/27/13/7/4/2/4. These define a source-based hypothesis, not verified paper labels. It was evaluated on six hardware features and on those features plus ERP; including ERP introduces a possible performance-proxy concern. All ten prediction sets were checked.

In the seven-feature hypothesis, team GDPC gives ARI 0.239292, NMI 0.312410 and homogeneity 0.221551. The authors' function gives 0.127517, 0.213973 and 0.133237 respectively. These scores do not recover the paper's target definition and are not substituted into the main table. Inputs, predictions and source remain in the [hypothesis archive](../results/machine_reconstruction/prp-uci-ranges-20261204/).
