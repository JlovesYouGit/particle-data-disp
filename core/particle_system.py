"""
Particle System Module
Manages particle physics simulation with MSN formula and Euler's law
"""

import numpy as np
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass, field
import math
import logging

logger = logging.getLogger(__name__)

@dataclass
class Particle:
    """Represents a single particle in the simulation"""
    id: int
    mass: float
    position: np.ndarray
    velocity: np.ndarray
    radius: float
    force: np.ndarray = field(default_factory=lambda: np.zeros(3))
    trajectory: List[np.ndarray] = field(default_factory=list)
    
    def __post_init__(self):
        self.position = np.array(self.position, dtype=np.float64)
        self.velocity = np.array(self.velocity, dtype=np.float64)
        self.force = np.array(self.force, dtype=np.float64)

class ParticleSystem:
    """Manages collection of particles and their interactions"""
    
    def __init__(self, config):
        self.config = config
        self.particles: List[Particle] = []
        self.step_count = 0
        self.collision_threshold = 2.0  # Minimum distance for collision detection
        
    def set_particles(self, particles: List[Particle]):
        """Set the particle collection"""
        self.particles = particles
        logger.info(f"Set {len(particles)} particles in system")
        
    def update_particles(self, forces: Dict[int, np.ndarray], dt: float):
        """Update particle positions using Euler's law of motion"""
        for particle in self.particles:
            # Get force for this particle
            force = forces.get(particle.id, np.zeros(3))
            particle.force = force
            
            # Euler's law: F = ma, therefore a = F/m
            acceleration = force / particle.mass
            
            # Update velocity: v = v0 + a*dt
            particle.velocity += acceleration * dt
            
            # Apply golden ratio rotation for trajectory optimization
            if self.step_count % 10 == 0:  # Apply every 10 steps
                particle.velocity = self._apply_golden_ratio_rotation(particle.velocity)
            
            # Update position: x = x0 + v*dt
            particle.position += particle.velocity * dt
            
            # Store trajectory point
            particle.trajectory.append(particle.position.copy())
            
            # Limit trajectory history to prevent memory issues
            if len(particle.trajectory) > 1000:
                particle.trajectory = particle.trajectory[-500:]
                
        self.step_count += 1
        
    def _apply_golden_ratio_rotation(self, velocity: np.ndarray) -> np.ndarray:
        """Apply golden ratio rotation to avoid collisions and optimize paths"""
        theta = self.config.golden_ratio * 2 * math.pi / 360  # Convert to radians
        
        # Create rotation matrix around Z-axis
        cos_theta = math.cos(theta)
        sin_theta = math.sin(theta)
        rotation_matrix = np.array([
            [cos_theta, -sin_theta, 0],
            [sin_theta, cos_theta, 0],
            [0, 0, 1]
        ])
        
        return rotation_matrix @ velocity
        
    def detect_collisions(self) -> List[Tuple[int, int]]:
        """Detect particle collisions using predictive path analysis"""
        collisions = []
        
        for i, p1 in enumerate(self.particles):
            for j, p2 in enumerate(self.particles[i+1:], i+1):
                # Calculate distance between particles
                distance = np.linalg.norm(p1.position - p2.position)
                min_distance = p1.radius + p2.radius
                
                if distance < min_distance * self.collision_threshold:
                    # Predict collision point based on current trajectories
                    collision_point = self._predict_collision_point(p1, p2)
                    if collision_point is not None:
                        collisions.append((i, j))
                        
        return collisions
    
    def _predict_collision_point(self, p1: Particle, p2: Particle) -> Optional[np.ndarray]:
        """Predict collision point based on particle trajectories"""
        # Simplified collision prediction using relative motion
        relative_pos = p2.position - p1.position
        relative_vel = p2.velocity - p1.velocity
        
        # Check if particles are moving toward each other
        if np.dot(relative_pos, relative_vel) >= 0:
            return None
            
        # Calculate time to closest approach
        t_closest = -np.dot(relative_pos, relative_vel) / np.dot(relative_vel, relative_vel)
        
        if t_closest < 0 or t_closest > 0.1:  # Limit prediction horizon
            return None
            
        # Calculate positions at closest approach
        p1_future = p1.position + p1.velocity * t_closest
        p2_future = p2.position + p2.velocity * t_closest
        
        distance_at_closest = np.linalg.norm(p2_future - p1_future)
        min_distance = p1.radius + p2.radius
        
        if distance_at_closest < min_distance:
            return (p1_future + p2_future) / 2  # Collision point
            
        return None
    
    def resolve_collisions(self, collisions: List[Tuple[int, int]]):
        """Resolve detected collisions using reverse motion sequence"""
        for i, j in collisions:
            p1, p2 = self.particles[i], self.particles[j]
            
            # Calculate collision normal
            collision_normal = (p2.position - p1.position)
            distance = np.linalg.norm(collision_normal)
            
            if distance > 0:
                collision_normal /= distance
            else:
                collision_normal = np.array([1, 0, 0])
                
            # Apply reverse motion with golden ratio
            self._apply_reverse_motion(p1, p2, collision_normal)
            
    def _apply_reverse_motion(self, p1: Particle, p2: Particle, normal: np.ndarray):
        """Apply reverse motion sequence using golden ratio"""
        # Calculate relative velocity along collision normal
        relative_velocity = np.dot(p1.velocity - p2.velocity, normal)
        
        if relative_velocity > 0:  # Particles moving apart
            return
            
        # Calculate impulse magnitude
        impulse = 2 * relative_velocity / (1/p1.mass + 1/p2.mass)
        
        # Apply impulse with golden ratio scaling
        golden_factor = self.config.golden_ratio / 2.0
        impulse_vector = impulse * normal * golden_factor
        
        p1.velocity -= impulse_vector / p1.mass
        p2.velocity += impulse_vector / p2.mass
        
        # Separate particles to avoid overlap
        overlap = (p1.radius + p2.radius) - np.linalg.norm(p2.position - p1.position)
        if overlap > 0:
            separation = normal * (overlap / 2 + 0.01)
            p1.position -= separation
            p2.position += separation
            
    def get_state(self) -> Dict:
        """Get current system state for compression"""
        state = {
            'step': self.step_count,
            'particles': []
        }
        
        for particle in self.particles:
            particle_state = {
                'id': particle.id,
                'mass': float(particle.mass),
                'position': particle.position.tolist(),
                'velocity': particle.velocity.tolist(),
                'radius': float(particle.radius),
                'force': particle.force.tolist()
            }
            state['particles'].append(particle_state)
            
        return state
    
    def calculate_system_energy(self) -> Dict[str, float]:
        """Calculate total system energy"""
        kinetic_energy = 0
        potential_energy = 0
        
        for particle in self.particles:
            # Kinetic energy: KE = 0.5 * m * v^2
            kinetic_energy += 0.5 * particle.mass * np.dot(particle.velocity, particle.velocity)
            
        # Calculate potential energy from particle interactions
        for i, p1 in enumerate(self.particles):
            for p2 in self.particles[i+1:]:
                distance = np.linalg.norm(p1.position - p2.position)
                if distance > 0:
                    # Simplified gravitational/electrostatic potential
                    potential_energy += (p1.mass * p2.mass) / distance
                    
        return {
            'kinetic': kinetic_energy,
            'potential': potential_energy,
            'total': kinetic_energy + potential_energy
        }
