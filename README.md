# Hybrid Quantum–Classical Optimization using QAOA

This project explores hybrid quantum–classical optimization using the **Quantum Approximate Optimization Algorithm (QAOA)**. A discrete optimization problem is mapped to an Ising Hamiltonian and solved using parameterized quantum circuits, with results benchmarked against classical exact solutions. The work demonstrates how quantum algorithms can be embedded within classical optimization pipelines.

## Project Overview

QAOA is a variational quantum algorithm designed to solve combinatorial optimization problems. This implementation:

- Defines a cost Hamiltonian in Ising form
- Implements parameterized QAOA circuits with adjustable depth
- Uses classical optimization to tune quantum circuit parameters
- Compares quantum approximate solutions to classical exact solutions
- Analyzes performance via approximation ratio vs circuit depth

## Features

- **Cost Function**: Ising model Hamiltonian for discrete optimization
- **QAOA Circuit**: Parameterized quantum circuit with configurable layers
- **Classical Solver**: Brute-force exact solver for benchmarking
- **Analysis Tools**: Approximation ratio computation and visualization
- **Noise Modeling**: Optional noise simulation for realistic quantum hardware
- **IBM Backend Support**: Ready for IBM Quantum simulator execution

## Requirements

```bash
pip install -r requirements.txt
```

### Dependencies
- Python 3.8+
- Qiskit 1.0+
- NumPy
- Matplotlib
- SciPy
- Jupyter (for notebooks)

## Project Structure

```
quantum-qaoa-optimization/
├── README.md
├── requirements.txt
├── src/
│   ├── cost_function.py      # Ising Hamiltonian definition
│   ├── qaoa.py                # QAOA circuit and optimization
│   ├── classical_solver.py   # Brute-force exact solver
│   └── analysis.py            # Performance analysis and plotting
├── notebooks/
│   └── experiments.ipynb      # Interactive experiments
└── results/
    └── approximation_ratio.png
```

## Quick Start

### Basic Usage

```python
from src.cost_function import IsingCostFunction
from src.qaoa import QAOA
from src.classical_solver import ClassicalSolver
from src.analysis import analyze_performance

# Define problem (4-qubit Ising model)
cost_fn = IsingCostFunction(num_qubits=4)

# Solve with QAOA
qaoa = QAOA(cost_fn, p=3)  # 3 layers
qaoa_result = qaoa.optimize()

# Compare with classical solution
classical = ClassicalSolver(cost_fn)
exact_result = classical.solve()

# Analyze
ratio = qaoa_result['energy'] / exact_result['energy']
print(f"Approximation ratio: {ratio:.4f}")
```

### Run Complete Analysis

```python
python -m src.analysis
```

This will:
1. Test QAOA at multiple circuit depths (p=1 to p=5)
2. Compare against classical exact solution
3. Generate approximation ratio plot
4. Save results to `results/`

## Example Results

The algorithm typically achieves:
- **p=1**: ~70-80% approximation ratio
- **p=3**: ~90-95% approximation ratio  
- **p=5**: ~95-99% approximation ratio

Results improve with circuit depth but require more classical optimization.

## Experiments Notebook

Open `notebooks/experiments.ipynb` to:
- Customize the Ising Hamiltonian
- Experiment with different optimizers
- Test noise models
- Visualize quantum states
- Run on IBM Quantum backends

## Advanced Usage

### Custom Hamiltonians

```python
# Define custom coupling matrix
import numpy as np
J = np.array([[0, -1, 0.5],
              [-1, 0, -1],
              [0.5, -1, 0]])
h = np.array([0.5, -0.3, 0.2])

cost_fn = IsingCostFunction(coupling=J, field=h)
```

### Noise Simulation

```python
qaoa = QAOA(cost_fn, p=3, use_noise=True, noise_model='ibm_cairo')
result = qaoa.optimize()
```

### IBM Backend

```python
from qiskit_ibm_runtime import QiskitRuntimeService

# service = QiskitRuntimeService(channel="ibm_quantum", token="YOUR_TOKEN")
# backend = service.backend("ibm_brisbane")
# qaoa = QAOA(cost_fn, p=3, backend=backend)
```

## Performance Metrics

- **Approximation Ratio**: Ratio of QAOA energy to optimal energy
- **Convergence**: Classical optimization iterations to convergence
- **Circuit Depth**: Number of QAOA layers (p-value)
- **Fidelity**: Overlap with exact ground state

## Contributing

Contributions welcome! Areas for improvement:
- Additional problem instances (MaxCut, graph coloring)
- Advanced optimizers (COBYLA, Adam)
- Quantum hardware experiments
- Performance benchmarks

## References

1. Farhi, E., Goldstone, J., & Gutmann, S. (2014). A Quantum Approximate Optimization Algorithm. arXiv:1411.4028
2. Qiskit Documentation: https://qiskit.org/
3. QAOA Tutorial: https://qiskit.org/textbook/ch-applications/qaoa.html

## License

MIT License - feel free to use for research and education.

## Author

Nikhil roy - [phy-nikhilroy@gmail.com]
---

**Note**: This is a research/educational implementation. For production quantum optimization, consider commercial platforms like IBM Quantum, Amazon Braket, or specialized QAOA frameworks.