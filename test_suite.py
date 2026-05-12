#!/usr/bin/env python3
"""
Comprehensive Test Suite for MSN Particle Physics Simulation
Tests all interconnected components and validates functionality
"""

import asyncio
import pytest
import numpy as np
import json
import time
from unittest.mock import Mock, patch
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from main import MSNSimulation, SimulationConfig
from core.particle_system import Particle, ParticleSystem
from core.msn_calculator import MSNCalculator
from core.data_compressor import DataCompressor
from core.ai_integration import AIIntegration
from core.hash_manager import HashManager
from core.superposition_manager import SuperpositionManager

class TestMSNParticleSimulation:
    """Test suite for MSN particle physics simulation"""
    
    @pytest.fixture
    def config(self):
        """Create test configuration"""
        return SimulationConfig(
            delay_min=100,  # Shorter for testing
            delay_max=1000,
            space_scale=100,
            golden_ratio=1.618033988749895,
            mass_constant=16.0,  # 4^2
            light_speed=299792458.0
        )
    
    @pytest.fixture
    def test_particles(self, config):
        """Create test particles"""
        particles = []
        for i in range(10):  # Small number for testing
            particle = Particle(
                id=i,
                mass=1e-25 * (i + 1),
                position=np.random.randn(3) * config.space_scale,
                velocity=np.random.randn(3) * 10,
                radius=1e-8 * (i + 1)
            )
            particles.append(particle)
        return particles
    
    @pytest.fixture
    def particle_system(self, config, test_particles):
        """Create particle system for testing"""
        system = ParticleSystem(config)
        system.set_particles(test_particles)
        return system
    
    @pytest.fixture
    def msn_calculator(self, config):
        """Create MSN calculator for testing"""
        return MSNCalculator(config)
    
    @pytest.fixture
    def data_compressor(self, config):
        """Create data compressor for testing"""
        return DataCompressor(config)
    
    @pytest.fixture
    def hash_manager(self, config):
        """Create hash manager for testing"""
        return HashManager(config)
    
    @pytest.fixture
    def superposition_manager(self, config):
        """Create superposition manager for testing"""
        return SuperpositionManager(config)
    
    def test_particle_creation(self, test_particles):
        """Test particle creation and properties"""
        for particle in test_particles:
            assert particle.id >= 0
            assert particle.mass > 0
            assert len(particle.position) == 3
            assert len(particle.velocity) == 3
            assert particle.radius > 0
            assert len(particle.force) == 3
            assert isinstance(particle.trajectory, list)
    
    def test_particle_system_initialization(self, particle_system):
        """Test particle system initialization"""
        assert len(particle_system.particles) == 10
        assert particle_system.step_count == 0
        assert particle_system.collision_threshold == 2.0
    
    def test_msn_force_calculation(self, msn_calculator, test_particles):
        """Test MSN force calculation"""
        forces = msn_calculator.calculate_forces(test_particles)
        
        assert len(forces) == len(test_particles)
        
        for particle_id, force in forces.items():
            assert isinstance(force, np.ndarray)
            assert len(force) == 3
            assert np.all(np.isfinite(force))
    
    def test_euler_law_application(self, msn_calculator, test_particles):
        """Test Euler's law application"""
        forces = msn_calculator.calculate_forces(test_particles)
        
        for particle in test_particles:
            euler_force = msn_calculator._calculate_euler_force(particle, test_particles)
            assert isinstance(euler_force, np.ndarray)
            assert len(euler_force) == 3
    
    def test_collision_detection(self, particle_system):
        """Test collision detection"""
        collisions = particle_system.detect_collisions()
        assert isinstance(collisions, list)
        
        for collision in collisions:
            assert len(collision) == 2
            assert isinstance(collision[0], int)
            assert isinstance(collision[1], int)
    
    def test_collision_resolution(self, particle_system):
        """Test collision resolution"""
        # Create particles that will collide
        p1 = Particle(0, 1e-25, np.array([0.0, 0.0, 0.0]), np.array([1.0, 0.0, 0.0]), 1e-8)
        p2 = Particle(1, 1e-25, np.array([1e-8, 0.0, 0.0]), np.array([-1.0, 0.0, 0.0]), 1e-8)
        
        particle_system.particles = [p1, p2]
        collisions = [(0, 1)]
        
        # Store initial velocities
        v1_initial = p1.velocity.copy()
        v2_initial = p2.velocity.copy()
        
        particle_system.resolve_collisions(collisions)
        
        # Velocities should change after collision
        assert not np.array_equal(p1.velocity, v1_initial)
        assert not np.array_equal(p2.velocity, v2_initial)
    
    def test_data_compression(self, data_compressor, particle_system):
        """Test data compression functionality"""
        state = particle_system.get_state()
        
        # Test compression
        compressed_data = asyncio.run(data_compressor.compress_state(state))
        assert isinstance(compressed_data, bytes)
        assert len(compressed_data) > 0
        
        # Test decompression
        decompressed_state = asyncio.run(data_compressor.decompress_state(compressed_data))
        assert isinstance(decompressed_state, dict)
        assert 'step' in decompressed_state
        assert 'particles' in decompressed_state
    
    def test_polar_coordinate_conversion(self, data_compressor):
        """Test polar coordinate conversion"""
        test_data = {
            'data': {
                'positions': [1.0, 0.0, 0.0, 0.0, 1.0, 0.0],
                'velocities': [10.0, 0.0, 0.0, 0.0, 10.0, 0.0]
            }
        }
        
        polar_data = data_compressor._apply_polar_conversion(test_data)
        
        # Check that positions were converted to polar
        positions = polar_data['data']['positions']
        assert len(positions) == 6  # Should maintain same length
        
        # Check for polar coordinates (r, theta, phi)
        for i in range(0, len(positions), 3):
            r = positions[i]
            assert r >= 0  # Radius should be non-negative
    
    def test_hash_generation(self, hash_manager):
        """Test hash generation"""
        test_data = b"test particle data"
        hash_value = hash_manager.generate_hash(test_data)
        
        assert isinstance(hash_value, str)
        assert len(hash_value) > 0
        assert all(c in '0123456789abcdef' for c in hash_value.lower())
    
    def test_parallel_hash_matching(self, hash_manager, test_particles):
        """Test parallel hash matching"""
        particle_hashes = hash_manager.parallel_hash_match(test_particles)
        
        assert len(particle_hashes) == len(test_particles)
        
        for particle_id, hash_value in particle_hashes.items():
            assert isinstance(particle_id, int)
            assert isinstance(hash_value, str)
            assert len(hash_value) > 0
    
    def test_superposition_extraction(self, superposition_manager, test_particles):
        """Test superposition state extraction"""
        superpositions = superposition_manager.extract_superpositions(test_particles)
        
        assert len(superpositions) == len(test_particles)
        
        for superposition in superpositions:
            assert 'particle_id' in superposition
            assert 'states' in superposition
            assert 'coherence' in superposition
            assert 'phase' in superposition
            assert 'energy_level' in superposition
            
            # Check states validity
            states = superposition['states']
            assert len(states) == 3  # ground, excited, superposition
            assert all(0 <= s <= 1 for s in states)
            assert abs(sum(states) - 1.0) < 1e-6  # Should sum to 1
    
    def test_vector_search(self, superposition_manager, test_particles):
        """Test vector similarity search"""
        # Extract superpositions first
        superposition_manager.extract_superpositions(test_particles)
        
        # Create query vector
        query_vector = np.random.rand(7)  # 7-dimensional state vector
        
        # Perform search
        results = superposition_manager.vector_search(query_vector, max_results=5)
        
        assert isinstance(results, list)
        assert len(results) <= 5
        
        for particle_id, similarity in results:
            assert isinstance(particle_id, int)
            assert isinstance(similarity, float)
            assert 0 <= similarity <= 1
    
    def test_system_energy_calculation(self, particle_system):
        """Test system energy calculation"""
        energy = particle_system.calculate_system_energy()
        
        assert 'kinetic' in energy
        assert 'potential' in energy
        assert 'total' in energy
        
        assert energy['kinetic'] >= 0
        assert energy['potential'] >= 0
        assert energy['total'] >= 0
    
    def test_temperature_calculation(self, msn_calculator, test_particles):
        """Test temperature calculation"""
        temperature = msn_calculator.calculate_temperature(test_particles)
        
        assert isinstance(temperature, float)
        assert temperature >= 0
    
    @pytest.mark.asyncio
    async def test_ai_integration_initialization(self, config):
        """Test AI integration initialization"""
        ai_integration = AIIntegration(config)
        await ai_integration.initialize()
        
        assert ai_integration.session is not None
        assert ai_integration.ai_config.model_name == "gemini-2.0-flash"
        
        await ai_integration.close()
    
    @pytest.mark.asyncio
    async def test_simulation_step(self, config):
        """Test single simulation step"""
        simulation = MSNSimulation(config)
        await simulation.initialize_simulation(num_particles=10)
        
        # Run one step
        step_result = await simulation.run_simulation_step(dt=0.01)
        
        assert 'step' in step_result
        assert 'particles' in step_result
        assert 'collisions' in step_result
        assert 'hash' in step_result
        assert 'superpositions' in step_result
        assert 'compressed_size' in step_result
        
        assert step_result['step'] == 1
        assert step_result['particles'] == 10
        assert isinstance(step_result['collisions'], int)
        assert isinstance(step_result['hash'], str)
        assert isinstance(step_result['superpositions'], int)
        assert isinstance(step_result['compressed_size'], int)
    
    @pytest.mark.asyncio
    async def test_full_simulation_run(self, config):
        """Test full simulation run"""
        simulation = MSNSimulation(config)
        await simulation.initialize_simulation(num_particles=5)
        
        # Run short test
        test_report = await simulation.run_test_phase(duration=0.1, frame_rate=10)
        
        assert 'test_duration' in test_report
        assert 'total_steps' in test_report
        assert 'average_fps' in test_report
        assert 'average_collisions_per_step' in test_report
        assert 'average_superpositions_per_step' in test_report
        assert 'final_state_hash' in test_report
        assert 'entropy_maximization' in test_report
        
        assert test_report['total_steps'] > 0
        assert test_report['average_fps'] > 0
    
    def test_interconnected_workflow(self, config, test_particles):
        """Test interconnected workflow between all components"""
        # Initialize all components
        particle_system = ParticleSystem(config)
        particle_system.set_particles(test_particles)
        
        msn_calculator = MSNCalculator(config)
        data_compressor = DataCompressor(config)
        hash_manager = HashManager(config)
        superposition_manager = SuperpositionManager(config)
        
        # Step 1: Calculate forces
        forces = msn_calculator.calculate_forces(test_particles)
        assert len(forces) == len(test_particles)
        
        # Step 2: Update particles
        particle_system.update_particles(forces, dt=0.01)
        assert particle_system.step_count == 1
        
        # Step 3: Get state and compress
        state = particle_system.get_state()
        compressed_data = asyncio.run(data_compressor.compress_state(state))
        assert len(compressed_data) > 0
        
        # Step 4: Generate hash
        state_hash = hash_manager.generate_hash(compressed_data)
        assert len(state_hash) > 0
        
        # Step 5: Extract superpositions
        superpositions = superposition_manager.extract_superpositions(test_particles)
        assert len(superpositions) == len(test_particles)
        
        # Step 6: Vector search
        if len(superposition_manager.state_vectors) > 0:
            query_vector = list(superposition_manager.state_vectors.values())[0]
            search_results = superposition_manager.vector_search(query_vector)
            assert isinstance(search_results, list)
        
        # Step 7: Calculate system metrics
        energy = particle_system.calculate_system_energy()
        assert 'total' in energy
        
        system_metrics = superposition_manager.calculate_system_entanglement()
        assert 'entanglement_density' in system_metrics

# Performance tests
class TestPerformance:
    """Performance tests for the simulation"""
    
    @pytest.mark.asyncio
    async def test_large_simulation_performance(self):
        """Test performance with larger particle count"""
        config = SimulationConfig(delay_min=10, delay_max=100, space_scale=50)
        simulation = MSNSimulation(config)
        
        start_time = time.time()
        await simulation.initialize_simulation(num_particles=100)
        init_time = time.time() - start_time
        
        start_time = time.time()
        test_report = await simulation.run_test_phase(duration=0.5, frame_rate=30)
        run_time = time.time() - start_time
        
        # Performance assertions
        assert init_time < 5.0  # Should initialize within 5 seconds
        assert run_time < 10.0  # Should run within 10 seconds
        assert test_report['average_fps'] > 0

if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v", "--tb=short"])
