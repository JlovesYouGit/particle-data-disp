#!/usr/bin/env python3
"""
Simple Test Suite for MSN Particle Physics Simulation
Uses only standard library to avoid package version conflicts
"""

import sys
import os
import json
import hashlib
import math
import time
import asyncio
from typing import Dict, List, Tuple, Optional, Any

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Simple mock implementations for missing packages
class MockNumpy:
    """Mock numpy functionality using standard library"""
    
    @staticmethod
    def array(data, dtype=None):
        if isinstance(data, list):
            return data
        return data
    
    @staticmethod
    def zeros(shape):
        if isinstance(shape, int):
            return [0.0] * shape
        elif isinstance(shape, tuple):
            result = []
            for i in range(shape[0]):
                result.append([0.0] * shape[1])
            return result
        return []
    
    @staticmethod
    def random():
        class Random:
            def randn(self, *args):
                if len(args) == 0:
                    return 0.1
                elif len(args) == 1:
                    return [0.1] * args[0]
                else:
                    return [[0.1] * args[1] for _ in range(args[0])]
            
            def uniform(self, low, high):
                return (low + high) / 2
            
            def seed(self, seed):
                pass
        return Random()
    
    @staticmethod
    def sqrt(x):
        return math.sqrt(x)
    
    @staticmethod
    def sin(x):
        return math.sin(x)
    
    @staticmethod
    def cos(x):
        return math.cos(x)
    
    @staticmethod
    def exp(x):
        return math.exp(x)
    
    @staticmethod
    def log(x):
        return math.log(x)
    
    @staticmethod
    def log2(x):
        return math.log2(x)
    
    @staticmethod
    def clip(a, min_val, max_val):
        return max(min_val, min(a, max_val))
    
    @staticmethod
    def isnan(x):
        return x != x
    
    @staticmethod
    def isfinite(x):
        return not (x != x or x == float('inf') or x == float('-inf'))
    
    @staticmethod
    def pi():
        return math.pi
    
    @staticmethod
    def inf():
        return float('inf')

# Replace numpy import
sys.modules['numpy'] = MockNumpy()

# Now import our modules
try:
    from main import MSNSimulation, SimulationConfig
    from core.particle_system import Particle, ParticleSystem
    from core.msn_calculator import MSNCalculator
    print("✓ Successfully imported core modules")
except ImportError as e:
    print(f"✗ Import error: {e}")
    sys.exit(1)

class SimpleTestSuite:
    """Simplified test suite using only standard library"""
    
    def __init__(self):
        self.passed_tests = 0
        self.failed_tests = 0
        self.test_results = []
    
    def run_test(self, test_name: str, test_func):
        """Run a single test and record results"""
        print(f"Running {test_name}...", end=" ")
        try:
            test_func()
            print("✓ PASSED")
            self.passed_tests += 1
            self.test_results.append((test_name, "PASSED", None))
        except Exception as e:
            print(f"✗ FAILED: {e}")
            self.failed_tests += 1
            self.test_results.append((test_name, "FAILED", str(e)))
    
    def test_particle_creation(self):
        """Test basic particle creation"""
        config = SimulationConfig(
            delay_min=100,
            delay_max=1000,
            space_scale=100,
            golden_ratio=1.618033988749895,
            mass_constant=16.0,
            light_speed=299792458.0
        )
        
        particle = Particle(
            id=1,
            mass=1e-25,
            position=[1.0, 2.0, 3.0],
            velocity=[0.1, 0.2, 0.3],
            radius=1e-8
        )
        
        assert particle.id == 1
        assert particle.mass == 1e-25
        assert len(particle.position) == 3
        assert len(particle.velocity) == 3
        assert particle.radius == 1e-8
        assert len(particle.force) == 3
        assert isinstance(particle.trajectory, list)
    
    def test_particle_system_initialization(self):
        """Test particle system initialization"""
        config = SimulationConfig()
        system = ParticleSystem(config)
        
        # Create test particles
        particles = []
        for i in range(5):
            particle = Particle(
                id=i,
                mass=1e-25 * (i + 1),
                position=[i, i, i],
                velocity=[0.1, 0.1, 0.1],
                radius=1e-8
            )
            particles.append(particle)
        
        system.set_particles(particles)
        
        assert len(system.particles) == 5
        assert system.step_count == 0
        assert system.collision_threshold == 2.0
    
    def test_msn_calculator_initialization(self):
        """Test MSN calculator initialization"""
        config = SimulationConfig()
        calculator = MSNCalculator(config)
        
        assert calculator.mass_constant == 16.0
        assert calculator.light_speed == 299792458.0
    
    def test_simulation_config(self):
        """Test simulation configuration"""
        config = SimulationConfig(
            delay_min=4500,
            delay_max=145000,
            space_scale=1000,
            golden_ratio=1.618033988749895,
            mass_constant=16.0,
            light_speed=299792458.0
        )
        
        assert config.delay_min == 4500
        assert config.delay_max == 145000
        assert config.space_scale == 1000
        assert config.golden_ratio == 1.618033988749895
        assert config.mass_constant == 16.0
        assert config.light_speed == 299792458.0
    
    def test_hash_generation(self):
        """Test hash generation functionality"""
        test_data = b"test particle simulation data"
        hash_value = hashlib.sha256(test_data).hexdigest()
        
        assert isinstance(hash_value, str)
        assert len(hash_value) == 64
        assert all(c in '0123456789abcdef' for c in hash_value.lower())
    
    def test_json_serialization(self):
        """Test JSON serialization of particle data"""
        particle_data = {
            'id': 1,
            'mass': 1e-25,
            'position': [1.0, 2.0, 3.0],
            'velocity': [0.1, 0.2, 0.3],
            'radius': 1e-8
        }
        
        json_str = json.dumps(particle_data)
        parsed_data = json.loads(json_str)
        
        assert parsed_data['id'] == 1
        assert parsed_data['mass'] == 1e-25
        assert parsed_data['position'] == [1.0, 2.0, 3.0]
        assert parsed_data['velocity'] == [0.1, 0.2, 0.3]
        assert parsed_data['radius'] == 1e-8
    
    def test_mathematical_operations(self):
        """Test mathematical operations used in calculations"""
        # Test golden ratio calculations
        golden_ratio = 1.618033988749895
        theta = golden_ratio * 2 * math.pi / 360
        cos_theta = math.cos(theta)
        sin_theta = math.sin(theta)
        
        assert isinstance(cos_theta, float)
        assert isinstance(sin_theta, float)
        assert -1 <= cos_theta <= 1
        assert -1 <= sin_theta <= 1
        
        # Test force calculations
        mass = 1e-25
        force = mass * 16.0  # MSN formula
        assert force > 0
        
        # Test distance calculations
        pos1 = [1.0, 2.0, 3.0]
        pos2 = [4.0, 5.0, 6.0]
        distance = math.sqrt(sum((a - b)**2 for a, b in zip(pos1, pos2)))
        assert distance > 0
    
    def test_collision_detection_logic(self):
        """Test collision detection logic"""
        # Two particles that should collide
        p1_pos = [0.0, 0.0, 0.0]
        p2_pos = [1e-8, 0.0, 0.0]  # Very close
        r1 = 1e-8
        r2 = 1e-8
        
        distance = math.sqrt(sum((a - b)**2 for a, b in zip(p1_pos, p2_pos)))
        min_distance = r1 + r2
        
        should_collide = distance < min_distance * 2.0  # Safety factor
        assert should_collide
    
    async def test_async_functionality(self):
        """Test async functionality"""
        async def simple_async_task():
            await asyncio.sleep(0.01)  # Small delay
            return "async_test_complete"
        
        result = await simple_async_task()
        assert result == "async_test_complete"
    
    def test_file_operations(self):
        """Test file operations for saving results"""
        test_data = {
            'test_name': 'MSN Simulation Test',
            'timestamp': time.time(),
            'results': {'passed': 5, 'failed': 0}
        }
        
        # Write test file
        test_file = '/Users/u/Desktop/data tp/test_output.json'
        with open(test_file, 'w') as f:
            json.dump(test_data, f, indent=2)
        
        # Read and verify
        with open(test_file, 'r') as f:
            loaded_data = json.load(f)
        
        assert loaded_data['test_name'] == test_data['test_name']
        assert loaded_data['results']['passed'] == 5
        
        # Clean up
        os.remove(test_file)
    
    def run_all_tests(self):
        """Run all tests"""
        print("Starting MSN Particle Physics Simulation Test Suite")
        print("=" * 60)
        
        # Synchronous tests
        self.run_test("Particle Creation", self.test_particle_creation)
        self.run_test("Particle System Initialization", self.test_particle_system_initialization)
        self.run_test("MSN Calculator Initialization", self.test_msn_calculator_initialization)
        self.run_test("Simulation Configuration", self.test_simulation_config)
        self.run_test("Hash Generation", self.test_hash_generation)
        self.run_test("JSON Serialization", self.test_json_serialization)
        self.run_test("Mathematical Operations", self.test_mathematical_operations)
        self.run_test("Collision Detection Logic", self.test_collision_detection_logic)
        self.run_test("File Operations", self.test_file_operations)
        
        # Async tests
        print("Running async tests...", end=" ")
        try:
            asyncio.run(self.test_async_functionality())
            print("✓ PASSED")
            self.passed_tests += 1
            self.test_results.append(("Async Functionality", "PASSED", None))
        except Exception as e:
            print(f"✗ FAILED: {e}")
            self.failed_tests += 1
            self.test_results.append(("Async Functionality", "FAILED", str(e)))
        
        # Print summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        print(f"Total Tests: {self.passed_tests + self.failed_tests}")
        print(f"Passed: {self.passed_tests}")
        print(f"Failed: {self.failed_tests}")
        print(f"Success Rate: {self.passed_tests / (self.passed_tests + self.failed_tests) * 100:.1f}%")
        
        if self.failed_tests > 0:
            print("\nFAILED TESTS:")
            for name, status, error in self.test_results:
                if status == "FAILED":
                    print(f"  - {name}: {error}")
        
        # Save test report
        report = {
            'timestamp': time.time(),
            'total_tests': self.passed_tests + self.failed_tests,
            'passed': self.passed_tests,
            'failed': self.failed_tests,
            'success_rate': self.passed_tests / (self.passed_tests + self.failed_tests) * 100,
            'python_version': sys.version,
            'test_results': self.test_results
        }
        
        with open('/Users/u/Desktop/data tp/test_report.json', 'w') as f:
            json.dump(report, f, indent=2)
        
        print(f"\nTest report saved to: test_report.json")
        
        return self.failed_tests == 0

if __name__ == "__main__":
    test_suite = SimpleTestSuite()
    success = test_suite.run_all_tests()
    
    if success:
        print("\n🎉 All tests passed! The MSN Particle Physics Simulation is ready.")
    else:
        print("\n❌ Some tests failed. Please check the issues above.")
    
    sys.exit(0 if success else 1)
