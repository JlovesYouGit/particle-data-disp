#!/usr/bin/env python3
"""
MSN Particle Physics Simulation Project
Main entry point for interconnected particle simulation and AI integration
"""

import asyncio
import numpy as np
from typing import List, Dict, Tuple, Optional
import logging
from dataclasses import dataclass
import json
import time

# Import core modules
from core.particle_system import ParticleSystem, Particle
from core.msn_calculator import MSNCalculator
from core.ai_integration import AIIntegration
from core.data_compressor import DataCompressor
from core.hash_manager import HashManager
from core.superposition_manager import SuperpositionManager

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class SimulationConfig:
    """Configuration for MSN simulation"""
    delay_min: int = 4500  # ms
    delay_max: int = 145000  # ms
    space_scale: int = 10**3
    golden_ratio: float = 1.618033988749895
    mass_constant: float = 4.0**2  # 4^2 from setting.md
    light_speed: float = 299792458.0  # m/s
    
class MSNSimulation:
    """Main simulation orchestrator"""
    
    def __init__(self, config: SimulationConfig):
        self.config = config
        self.particle_system = ParticleSystem(config)
        self.msn_calculator = MSNCalculator(config)
        self.ai_integration = AIIntegration(config)
        self.data_compressor = DataCompressor(config)
        self.hash_manager = HashManager(config)
        self.superposition_manager = SuperpositionManager(config)
        
    async def initialize_simulation(self, num_particles: int = 1000):
        """Initialize particle system with MSN parameters"""
        logger.info(f"Initializing simulation with {num_particles} particles")
        
        # Create particles with MSN formula
        particles = []
        for i in range(num_particles):
            particle = Particle(
                id=i,
                mass=np.random.uniform(1e-26, 1e-24),  # kg range for nanoparticles
                position=np.random.randn(3) * self.config.space_scale,
                velocity=np.random.randn(3) * 100,  # m/s
                radius=np.random.uniform(1e-9, 1e-7)  # nanometer range
            )
            particles.append(particle)
            
        self.particle_system.set_particles(particles)
        await self.ai_integration.initialize()
        
    async def run_simulation_step(self, dt: float = 0.001):
        """Run single simulation step with all interconnected systems"""
        
        # 1. Calculate MSN forces and particle motion
        forces = self.msn_calculator.calculate_forces(self.particle_system.particles)
        
        # 2. Update particle positions using Euler's law
        self.particle_system.update_particles(forces, dt)
        
        # 3. Apply collision detection and avoidance
        collisions = self.particle_system.detect_collisions()
        if collisions:
            self.particle_system.resolve_collisions(collisions)
            
        # 4. Compress current state data
        compressed_data = await self.data_compressor.compress_state(
            self.particle_system.get_state()
        )
        
        # 5. Generate hash for current state
        state_hash = self.hash_manager.generate_hash(compressed_data)
        
        # 6. Extract superposition states
        superpositions = self.superposition_manager.extract_superpositions(
            self.particle_system.particles
        )
        
        # 7. Process through AI integration
        ai_response = await self.ai_integration.process_state(
            compressed_data, state_hash, superpositions
        )
        
        # 8. Apply AI feedback to particle system
        if ai_response:
            await self.apply_ai_feedback(ai_response)
            
        return {
            'step': self.particle_system.step_count,
            'particles': len(self.particle_system.particles),
            'collisions': len(collisions),
            'hash': state_hash,
            'superpositions': len(superpositions),
            'compressed_size': len(compressed_data)
        }
    
    async def apply_ai_feedback(self, ai_response: Dict):
        """Apply AI feedback to modify particle behavior"""
        if 'trajectory_adjustments' in ai_response:
            for adj in ai_response['trajectory_adjustments']:
                particle_id = adj['particle_id']
                if particle_id < len(self.particle_system.particles):
                    particle = self.particle_system.particles[particle_id]
                    particle.velocity += np.array(adj['velocity_delta'])
                    
    async def run_test_phase(self, duration: float = 10.0, frame_rate: int = 60):
        """Run test phase with optimized frame rates"""
        logger.info(f"Starting test phase: {duration}s at {frame_rate} FPS")
        
        dt = 1.0 / frame_rate
        steps = int(duration * frame_rate)
        results = []
        
        start_time = time.time()
        
        for step in range(steps):
            step_result = await self.run_simulation_step(dt)
            results.append(step_result)
            
            # Apply delay flags within specified range
            if step % 100 == 0:  # Every 100 steps
                delay = np.random.uniform(
                    self.config.delay_min / 1000.0,
                    self.config.delay_max / 1000.0
                )
                await asyncio.sleep(delay)
                
        end_time = time.time()
        actual_duration = end_time - start_time
        
        # Generate test report
        report = self.generate_test_report(results, actual_duration)
        return report
    
    def generate_test_report(self, results: List[Dict], duration: float) -> Dict:
        """Generate comprehensive test report"""
        total_steps = len(results)
        avg_collisions = np.mean([r['collisions'] for r in results])
        avg_superpositions = np.mean([r['superpositions'] for r in results])
        
        return {
            'test_duration': duration,
            'total_steps': total_steps,
            'average_fps': total_steps / duration,
            'average_collisions_per_step': avg_collisions,
            'average_superpositions_per_step': avg_superpositions,
            'final_state_hash': results[-1]['hash'] if results else None,
            'entropy_maximization': self.calculate_entropy_metrics(results)
        }
    
    def calculate_entropy_metrics(self, results: List[Dict]) -> Dict:
        """Calculate entropy and data flow metrics"""
        if not results:
            return {}
            
        # Calculate Shannon entropy of hash distribution
        hash_counts = {}
        for result in results:
            h = result['hash']
            hash_counts[h] = hash_counts.get(h, 0) + 1
            
        total = sum(hash_counts.values())
        entropy = -sum((count/total) * np.log2(count/total) 
                      for count in hash_counts.values())
        
        return {
            'hash_entropy': entropy,
            'unique_states': len(hash_counts),
            'state_diversity': len(hash_counts) / total
        }

async def main():
    """Main entry point"""
    logger.info("Starting MSN Particle Physics Simulation")
    
    # Initialize configuration
    config = SimulationConfig()
    
    # Create simulation instance
    simulation = MSNSimulation(config)
    
    # Initialize with particles
    await simulation.initialize_simulation(num_particles=1000)
    
    # Run test phase
    test_report = await simulation.run_test_phase(duration=5.0, frame_rate=30)
    
    # Output results
    logger.info("Test Phase Complete")
    logger.info(f"Results: {json.dumps(test_report, indent=2)}")
    
    # Save final report
    with open('/Users/u/Desktop/data tp/test_report.json', 'w') as f:
        json.dump(test_report, f, indent=2)
    
    logger.info("Simulation completed successfully")

if __name__ == "__main__":
    asyncio.run(main())
