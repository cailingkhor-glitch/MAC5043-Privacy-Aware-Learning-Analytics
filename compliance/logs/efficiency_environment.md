# Computational Efficiency and Scalability Environment

Date: 17 December 2026

## Hardware

- Processor: AMD Ryzen 9 8945H
- Physical cores: 8
- Logical processors: 16
- Reported maximum clock speed: 4001 MHz
- OS-reported total physical memory: 31.29 GiB
- Computing device: CPU
- Operating system: Windows 11 Home Single Language, 64-bit, build 26300

## Software

- Python: 3.13.5
- PyTorch: 2.15.0+cpu
- Opacus: 1.6.0
- Flower: 1.46.0
- Scikit-learn: 1.9.1
- Pandas: 3.1.1
- NumPy: 2.5.5
- SciPy: 1.18.1
- psutil: 7.2.2
- Psycopg: 3.3.9

## Measurement methodology

- Training duration: recorded by the model training implementation.
- Pipeline duration: measured using time.perf_counter around the training script execution.
- Peak memory: Windows process peak working set measured using psutil and converted to MiB.
- Each supplementary profiling configuration was executed in a separate Python process.
- FedAvg scalability used 2, 5 and 10 simulated clients with a fixed dataset and single seed per configuration.
- Communication volume was estimated from model parameter payloads, not measured network traffic.

## Limitations

Measurements are hardware-dependent and may vary with background workloads. Peak working set is process-level memory, not training-only or total system memory. Local simulation does not establish real-world distributed network scalability. Single-run measurements do not establish statistical significance.
