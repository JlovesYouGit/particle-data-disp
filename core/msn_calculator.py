"""
MSN Calculator Module
Implements MSN formula and Euler's law for particle motion calculations
"""

import numpy as np
from typing import Dict, List, Optional
import math
import logging

logger = logging.getLogger(__name__)

class MSNCalculator:
    """Calculates forces and motion using MSN formula and Euler's law"""
    
    def __init__(self, config):
        self.config = config
        self.mass_constant = config.mass_constant  # 4^2 from setting.md
        self.light_speed = config.light_speed
        
    def calculate_forces(self, particles: List) -> Dict[int, np.ndarray]:
        """Calculate forces on all particles using MSN formula"""
        forces = {}
        
        for i, particle in enumerate(particles):
            total_force = np.zeros(3)
            
            # 1. Calculate MSN force: MC = 4^2 of mass incoming translative motion
            msn_force = self._calculate_msn_force(particle, particles)
            total_force += msn_force
            
            # 2. Apply Euler's law for rotational dynamics
            euler_force = self._calculate_euler_force(particle, particles)
            total_force += euler_force
            
            # 3. Add collision avoidance forces
            avoidance_force = self._calculate_collision_avoidance(particle, particles)
            total_force += avoidance_force
            
            # 4. Apply golden ratio trajectory optimization
            trajectory_force = self._calculate_trajectory_optimization(particle)
            total_force += trajectory_force
            
            forces[particle.id] = total_force
            
        return forces
    
    def _calculate_msn_force(self, particle: 'Particle', all_particles: List['Particle']) -> np.ndarray:
        """Calculate MSN force: Mass to Soned Nanometer radius"""
        # MSN formula: F = MC where M is mass and C = 4^2 for translative motion
        base_force = particle.mass * self.mass_constant
        
        # Apply nanometer radius scaling
        radius_factor = 1e9 / particle.radius  # Scale by inverse radius (nm scale)
        
        # Calculate translative motion component
        velocity_magnitude = np.linalg.norm(particle.velocity)
        if velocity_magnitude > 0:
            translative_direction = particle.velocity / velocity_magnitude
        else:
            translative_direction = np.array([1, 0, 0])
            
        # Apply force in direction of motion
        msn_force = translative_direction * base_force * radius_factor * 0.001  # Scale down for stability
        
        return msn_force
    
    def _calculate_euler_force(self, particle: 'Particle', all_particles: List['Particle']) -> np.ndarray:
        """Apply Euler's law for rotational dynamics"""
        # Euler's first law: F = ma (already handled in particle system)
        # Euler's second law: M = Iα (torque = moment of inertia × angular acceleration)
        
        # Calculate moment of inertia for spherical particle
        moment_of_inertia = (2/5) * particle.mass * particle.radius**2
        
        # Calculate angular velocity from particle motion
        if len(particle.trajectory) > 1:
            # Estimate angular velocity from trajectory curvature
            recent_positions = particle.trajectory[-10:] if len(particle.trajectory) >= 10 else particle.trajectory
            if len(recent_positions) >= 2:
                # Calculate curvature-based angular velocity
                p1, p2 = recent_positions[-2], recent_positions[-1]
                displacement = p2 - p1
                if np.linalg.norm(displacement) > 0:
                    # Simplified angular velocity estimation
                    angular_velocity = np.linalg.norm(particle.velocity) / (particle.radius * 100)  # Scale factor
                    angular_acceleration = angular_velocity * 0.1  # Simplified
                    
                    # Calculate torque
                    torque = moment_of_inertia * angular_acceleration
                    
                    # Convert torque to linear force
                    euler_force = np.array([0, torque / particle.radius, 0])  # Apply in Y direction
                    return euler_force * 0.01  # Scale down for stability
                    
        return np.zeros(3)
    
    def _calculate_collision_avoidance(self, particle: 'Particle', all_particles: List['Particle']) -> np.ndarray:
        """Calculate collision avoidance force using predictive path analysis"""
        avoidance_force = np.zeros(3)
        
        for other in all_particles:
            if other.id == particle.id:
                continue
                
            # Calculate current distance
            distance_vector = other.position - particle.position
            distance = np.linalg.norm(distance_vector)
            
            # Check for potential collision
            min_safe_distance = (particle.radius + other.radius) * 3  # Safety factor
            if distance < min_safe_distance and distance > 0:
                # Calculate repulsive force
                force_magnitude = (min_safe_distance - distance) / min_safe_distance
                force_direction = -distance_vector / distance  # Away from other particle
                
                # Apply force with inverse square law
                avoidance_force += force_direction * force_magnitude * particle.mass * 0.1
                
        return avoidance_force
    
    def _calculate_trajectory_optimization(self, particle: 'Particle') -> np.ndarray:
        """Apply golden ratio optimization to particle trajectory"""
        # Use golden ratio to create optimal trajectory
        golden_angle = self.config.golden_ratio * 2 * math.pi / 360  # Convert to radians
        
        # Create rotation matrix for trajectory optimization
        cos_angle = math.cos(golden_angle)
        sin_angle = math.sin(golden_angle)
        
        # Apply small rotational force to optimize path
        if np.linalg.norm(particle.velocity) > 0:
            # Perpendicular force for trajectory adjustment
            velocity_direction = particle.velocity / np.linalg.norm(particle.velocity)
            perpendicular = np.array([-velocity_direction[1], velocity_direction[0], 0])
            
            optimization_force = perpendicular * math.sin(golden_angle) * particle.mass * 0.001
            return optimization_force
            
        return np.zeros(3)
    
    def calculate_particle_interaction(self, p1: 'Particle', p2: 'Particle') -> np.ndarray:
        """Calculate interaction force between two particles"""
        distance_vector = p2.position - p1.position
        distance = np.linalg.norm(distance_vector)
        
        if distance == 0:
            return np.zeros(3)
            
        distance_unit = distance_vector / distance
        
        # Lennard-Jones-like potential for realistic particle interaction
        sigma = (p1.radius + p2.radius)
        epsilon = 0.001  # Interaction strength
        
        if distance < sigma * 3:  # Cutoff distance
            # Lennard-Jones force
            r_ratio = sigma / distance
            force_magnitude = 24 * epsilon * (2 * r_ratio**13 - r_ratio**7) / distance
            
            return distance_unit * force_magnitude
            
        return np.zeros(3)
    
    def calculate_system_pressure(self, particles: List['Particle'], volume: float) -> float:
        """Calculate system pressure using ideal gas law approximation"""
        if volume <= 0:
            return 0
            
        # Calculate total kinetic energy
        total_kinetic_energy = 0
        for particle in particles:
            kinetic_energy = 0.5 * particle.mass * np.dot(particle.velocity, particle.velocity)
            total_kinetic_energy += kinetic_energy
            
        # Pressure from kinetic theory: P = (2/3) * (KE / V)
        pressure = (2/3) * total_kinetic_energy / volume
        
        return pressure
    
    def calculate_temperature(self, particles: List['Particle']) -> float:
        """Calculate system temperature from kinetic energy"""
        if not particles:
            return 0
            
        # Average kinetic energy per particle
        total_kinetic_energy = 0
        for particle in particles:
            kinetic_energy = 0.5 * particle.mass * np.dot(particle.velocity, particle.velocity)
            total_kinetic_energy += kinetic_energy
            
        avg_kinetic_energy = total_kinetic_energy / len(particles)
        
        # Temperature from kinetic theory: (3/2)kT = KE_avg
        # Using Boltzmann constant k = 1.380649e-23 J/K
        k_b = 1.380649e-23
        temperature = (2/3) * avg_kinetic_energy / k_b
        
        return temperature
