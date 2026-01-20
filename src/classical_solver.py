"""
Classical Brute-Force Solver
"""

import numpy as np
from typing import Dict, List, Tuple
from itertools import product

from .cost_function import IsingCostFunction

class ClassicalSolver:
    """Exact solver using brute-force enumeration."""
    
    def __init__(self, cost_function: IsingCostFunction):
        self.cost_function = cost_function
        self.num_qubits = cost_function.num_qubits
        
        if self.num_qubits > 20:
            raise ValueError(f"Solver infeasible for {self.num_qubits} qubits")
    
    def solve(self) -> Dict:
        print(f"Enumerating 2^{self.num_qubits} = {2**self.num_qubits} configurations...")
        
        all_bitstrings = [''.join(bits) for bits in product('01', repeat=self.num_qubits)]
        energies = [(bs, self.cost_function.evaluate(bs)) for bs in all_bitstrings]
        energies.sort(key=lambda x: x[1])
        
        ground_energy = energies[0][1]
        ground_states = [bs for bs, e in energies if abs(e - ground_energy) < 1e-10]
        
        return {
            'energy': ground_energy,
            'bitstring': ground_states[0],
            'ground_states': ground_states,
            'degeneracy': len(ground_states),
            'all_energies': [e for _, e in energies],
            'all_bitstrings': [bs for bs, _ in energies]
        }
    
    def get_energy_spectrum(self) -> Tuple[np.ndarray, List[str]]:
        result = self.solve()
        return np.array(result['all_energies']), result['all_bitstrings']