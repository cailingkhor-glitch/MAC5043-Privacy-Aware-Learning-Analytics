# Supplementary Model Storage Comparison

| Configuration | Payload (bytes) | Serialized model (bytes) | Serialized model (KiB) | Additional serialized bytes |
|---|---:|---:|---:|---:|
| Random Forest | 127,167,840 | 127,385,149 | 124,399.5596 | 217,309 |
| Matched Neural Network | 43,524 | 46,293 | 45.2080 | 2,769 |
| DP-SGD (epsilon=1) | 43,524 | 46,293 | 45.2080 | 2,769 |
| DP-SGD (epsilon=3) | 43,524 | 46,293 | 45.2080 | 2,769 |
| DP-SGD (epsilon=5) | 43,524 | 46,293 | 45.2080 | 2,769 |
| DP-SGD (epsilon=10) | 43,524 | 46,293 | 45.2080 | 2,769 |
| FedAvg | 43,524 | 46,293 | 45.2080 | 2,769 |

One representative run per configuration using model seed 42 and the original fixed experimental configurations.

Random Forest serialization includes the fitted preprocessing pipeline. Neural models use the underlying PyTorch state dictionary.

The measurement excludes optimizer state, database storage and total deployment storage.

Serialization was performed in memory. Trained weights were not exported by the supplementary storage measurement.

These supplementary measurements do not replace the original experiments.
