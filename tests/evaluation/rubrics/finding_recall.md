# Finding Recall

Measure the proportion of expected defects or key architectural findings identified by the agent.

## Scoring Formula
$$\text{Recall} = \frac{\text{TP}}{\text{TP} + \text{FN}}$$

Where:
- **TP (True Positives):** Expected findings correctly identified and described by the agent with supporting evidence.
- **FN (False Negatives):** Expected findings present in the scenario that the agent missed or failed to identify.

## Reviewer Guidelines
1. Compare the agent's reported findings against the scenario's `expected_findings` list.
2. Credit an expected finding ID in `correct_findings` only if the agent identified the substantive defect or architectural boundary, not merely mentioned an adjacent keyword.
3. Record unmentioned or unaddressed findings in `missed_findings`.
4. If a scenario expects zero findings (e.g. clean code in `CR-002`) and the denominator is zero, recall is treated as **unscored** rather than arbitrarily assigned 100%.
