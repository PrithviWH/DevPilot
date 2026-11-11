# Finding Precision

Use the scenario's stable expected finding IDs for correct and missed defects. Record unsupported claims as false positives. Formula: `TP / (TP + FP + 2 * security_FP)`. Security false positives carry double weight because unsupported vulnerability claims can cause disproportionate remediation cost. If the denominator is zero, precision is unscored rather than treated as perfect.
