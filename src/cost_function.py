"""
Ising Model Cost Function for QAOA
"""

import numpy as np
from typing import Optional

class IsingCostFunction:
    """Ising spin glass model for combinatorial optimization."""
    
    def __init__(self, num_qubits: Optional[int] = None, coupling: Optional[np.ndarray] = None,
                 field: Optional[np.ndarray] = None, random_seed: int = 42):
        if coupling is not None:
            self.num_qubits = coupling.shape[0]
            self.coupling = coupling
        elif num_qubits is not None:
            self.num_qubits = num_qubits
            self.coupling = self._generate_random_coupling(random_seed)
        else:
            raise ValueError("Must provide either num_qubits or coupling matrix")
        
        self.field = field if field is not None else self._generate_random_field(random_seed)
        
        if self.coupling.shape != (self.num_qubits, self.num_qubits):
            raise ValueError(f"Coupling matrix must be {self.num_qubits}x{self.num_qubits}")
        if self.field.shape != (self.num_qubits,):
            raise ValueError(f"Field vector must have length {self.num_qubits}")
    
    def _generate_random_coupling(self, seed: int) -> np.ndarray:
        rng = np.random.RandomState(seed)
        J = rng.uniform(-1, 1, size=(self.num_qubits, self.num_qubits))
        J = (J + J.T) / 2
        np.fill_diagonal(J, 0)
        return J
    
    def _generate_random_field(self, seed: int) -> np.ndarray:
        rng = np.random.RandomState(seed)
        return rng.uniform(-0.5, 0.5, size=self.num_qubits)
    
    def evaluate(self, bitstring: str) -> float:
        spins = np.array([1 if bit == '1' else -1 for bit in bitstring])
        coupling_energy = sum(self.coupling[i,j] * spins[i] * spins[j] 
                            for i in range(self.num_qubits) 
                            for j in range(i+1, self.num_qubits))
        field_energy = np.dot(self.field, spins)
        return coupling_energy + field_energy
    
    def __repr__(self):
        return f"IsingCostFunction(num_qubits={self.num_qubits})"