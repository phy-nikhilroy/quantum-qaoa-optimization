"""
QAOA Implementation
"""

import numpy as np
from typing import Dict, Optional
from qiskit import QuantumCircuit
from qiskit_aer import AerSimulator
from scipy.optimize import minimize

from .cost_function import IsingCostFunction

class QAOA:
    """Quantum Approximate Optimization Algorithm implementation."""
    
    def __init__(self, cost_function: IsingCostFunction, p: int = 1, optimizer: str = 'COBYLA', maxiter: int = 100):
        self.cost_function = cost_function
        self.num_qubits = cost_function.num_qubits
        self.p = p
        self.optimizer_name = optimizer
        self.maxiter = maxiter
        self.backend = AerSimulator()
        self.optimization_history = []
    
    def create_qaoa_circuit(self, gamma: np.ndarray, beta: np.ndarray) -> QuantumCircuit:
        qc = QuantumCircuit(self.num_qubits)
        qc.h(range(self.num_qubits))
        
        for layer in range(self.p):
            self._apply_cost_layer(qc, gamma[layer])
            self._apply_mixer_layer(qc, beta[layer])
        
        qc.measure_all()
        return qc
    
    def _apply_cost_layer(self, qc: QuantumCircuit, gamma: float):
        for i in range(self.num_qubits):
            for j in range(i+1, self.num_qubits):
                if abs(self.cost_function.coupling[i, j]) > 1e-10:
                    qc.rzz(2 * gamma * self.cost_function.coupling[i, j], i, j)
        for i in range(self.num_qubits):
            if abs(self.cost_function.field[i]) > 1e-10:
                qc.rz(2 * gamma * self.cost_function.field[i], i)
    
    def _apply_mixer_layer(self, qc: QuantumCircuit, beta: float):
        for i in range(self.num_qubits):
            qc.rx(2 * beta, i)
    
    def compute_expectation(self, gamma: np.ndarray, beta: np.ndarray) -> float:
        qc = self.create_qaoa_circuit(gamma, beta)
        result = self.backend.run(qc, shots=1024).result()
        counts = result.get_counts()
        
        expectation = 0.0
        total_shots = sum(counts.values())
        
        for bitstring, count in counts.items():
            bitstring_clean = bitstring.replace(' ', '')
            prob = count / total_shots
            energy = self.cost_function.evaluate(bitstring_clean)
            expectation += prob * energy
        
        return expectation
    
    def objective_function(self, params: np.ndarray) -> float:
        gamma = params[:self.p]
        beta = params[self.p:]
        expectation = self.compute_expectation(gamma, beta)
        self.optimization_history.append(expectation)
        return expectation
    
    def optimize(self, initial_params: Optional[np.ndarray] = None) -> Dict:
        if initial_params is None:
            initial_params = np.concatenate([
                np.random.uniform(0, np.pi, self.p),
                np.random.uniform(0, np.pi, self.p)
            ])
        
        print(f"Optimizing QAOA with p={self.p} layers...")
        self.optimization_history = []
        
        result = minimize(self.objective_function, initial_params, 
                         method=self.optimizer_name, options={'maxiter': self.maxiter})
        
        optimal_gamma = result.x[:self.p]
        optimal_beta = result.x[self.p:]
        
        final_qc = self.create_qaoa_circuit(optimal_gamma, optimal_beta)
        final_result = self.backend.run(final_qc, shots=2048).result()
        counts = final_result.get_counts()
        best_bitstring = max(counts.items(), key=lambda x: x[1])[0].replace(' ', '')
        
        return {
            'energy': result.fun,
            'params': {'gamma': optimal_gamma, 'beta': optimal_beta},
            'bitstring': best_bitstring,
            'counts': counts,
            'history': self.optimization_history,
            'success': result.success
        }