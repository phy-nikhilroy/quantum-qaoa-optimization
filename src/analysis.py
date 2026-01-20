"""
Performance Analysis and Visualization
"""

import numpy as np
import matplotlib.pyplot as plt
from typing import List, Dict, Tuple
import os

from .cost_function import IsingCostFunction
from .qaoa import QAOA
from .classical_solver import ClassicalSolver

class PerformanceAnalyzer:
    """Analyzes QAOA performance."""
    
    def __init__(self, cost_function: IsingCostFunction):
        self.cost_function = cost_function
        self.classical_result = None
        self.qaoa_results = {}
    
    def run_classical_benchmark(self):
        print("Computing exact solution...")
        solver = ClassicalSolver(self.cost_function)
        self.classical_result = solver.solve()
        print(f"Ground energy: {self.classical_result['energy']:.4f}")
        print(f"Ground state: {self.classical_result['bitstring']}\n")
    
    def run_qaoa_sweep(self, p_values: List[int], trials_per_p: int = 3) -> Dict:
        if self.classical_result is None:
            self.run_classical_benchmark()
        
        for p in p_values:
            print(f"\n{'='*50}\nRunning QAOA with p={p}\n{'='*50}")
            
            trial_results = []
            for trial in range(trials_per_p):
                print(f"Trial {trial+1}/{trials_per_p}")
                qaoa = QAOA(self.cost_function, p=p, optimizer='COBYLA', maxiter=100)
                result = qaoa.optimize()
                
                ratio = result['energy'] / self.classical_result['energy']
                result['approximation_ratio'] = ratio
                print(f"  Energy: {result['energy']:.4f}, Ratio: {ratio:.4f}")
                
                trial_results.append(result)
            
            best_result = min(trial_results, key=lambda x: x['energy'])
            self.qaoa_results[p] = {
                'best': best_result,
                'all_trials': trial_results,
                'mean_ratio': np.mean([r['approximation_ratio'] for r in trial_results]),
                'std_ratio': np.std([r['approximation_ratio'] for r in trial_results])
            }
        
        return self.qaoa_results
    
    def plot_approximation_ratio(self, save_path: str = 'results/approximation_ratio.png'):
        p_values = sorted(self.qaoa_results.keys())
        mean_ratios = [self.qaoa_results[p]['mean_ratio'] for p in p_values]
        std_ratios = [self.qaoa_results[p]['std_ratio'] for p in p_values]
        
        plt.figure(figsize=(10, 6))
        plt.errorbar(p_values, mean_ratios, yerr=std_ratios, marker='o', 
                    linewidth=2, markersize=8, capsize=5, label='QAOA')
        plt.axhline(y=1.0, color='r', linestyle='--', linewidth=2, label='Optimal')
        plt.xlabel('Circuit Depth (p)', fontsize=12)
        plt.ylabel('Approximation Ratio', fontsize=12)
        plt.title(f'QAOA Performance ({self.cost_function.num_qubits} qubits)', fontsize=14)
        plt.legend(fontsize=11)
        plt.grid(True, alpha=0.3)
        plt.ylim([0, 1.1])
        
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        plt.savefig(save_path, dpi=300, bbox_inches='tight')
        print(f"\nPlot saved to {save_path}")
        plt.close()
    
    def generate_report(self) -> str:
        report = ["="*60, "QAOA PERFORMANCE REPORT", "="*60]
        report.append(f"\nProblem: {self.cost_function}")
        report.append(f"Ground energy: {self.classical_result['energy']:.4f}")
        report.append(f"Ground state: {self.classical_result['bitstring']}")
        report.append(f"\n{'='*60}\nResults by Circuit Depth\n{'='*60}")
        
        for p in sorted(self.qaoa_results.keys()):
            result = self.qaoa_results[p]
            report.append(f"\np={p}:")
            report.append(f"  Mean ratio: {result['mean_ratio']:.4f} ± {result['std_ratio']:.4f}")
            report.append(f"  Best energy: {result['best']['energy']:.4f}")
        
        return '\n'.join(report)

def main():
    print("="*60 + "\nQAOA PERFORMANCE ANALYSIS\n" + "="*60)
    
    cost_fn = IsingCostFunction(num_qubits=4, random_seed=42)
    analyzer = PerformanceAnalyzer(cost_fn)
    
    p_values = [1, 2, 3, 4, 5]
    analyzer.run_qaoa_sweep(p_values, trials_per_p=3)
    analyzer.plot_approximation_ratio()
    
    report = analyzer.generate_report()
    print(report)
    
    os.makedirs('results', exist_ok=True)
    with open('results/report.txt', 'w') as f:
        f.write(report)
    print("\nReport saved to results/report.txt")

if __name__ == "__main__":
    main()