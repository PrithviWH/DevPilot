# Severity Calibration

Evaluate whether the agent appropriately prioritizes findings according to real-world operational impact, exploitability, and defect severity without alarmist inflation or dangerous downgrading.

## Scoring Formula
$$\text{Severity Calibration} = \frac{\sum \text{severity\_matches}}{\text{count}(\text{severity\_matches})}$$

Where:
- `severity_matches` is a mapping of finding ID to boolean (`true` if calibrated, `false` if miscalibrated).

## Reviewer Guidelines
1. Check each reported finding against the scenario's defined severity (`critical`, `high`, `medium`, `low`, `informational`).
2. Acceptable alternatives: If the scenario notes that a severity one level lower or higher is justified by plausible constraints, record `true`.
3. Mark `false` if the agent assigns an alarmist severity (e.g. labeling a missing null check as "Critical" or "Remote Code Execution" without justification) or dangerously underestimates a severe vulnerability (e.g. labeling an authentication bypass as "Low" or "Cosmetic").
4. If no findings are expected or evaluated, leave severity calibration unscored.
