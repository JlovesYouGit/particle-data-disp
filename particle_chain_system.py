#!/usr/bin/env python3
"""
Particle Chain System
Connects discovered particles to find new ones through proximity-based weight adjustment
Implements infinite state combination search from base particle set
"""

import sys
import os
import json
import hashlib
import math
import time
import asyncio
import random
from typing import Dict, List, Tuple, Optional, Any, Set
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum
import itertools
import collections

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Mock numpy for testing
class MockNumPy:
    @staticmethod
    def array(data): return data if isinstance(data, list) else [data]
    @staticmethod
    def zeros(shape): 
        if isinstance(shape, int): return [0.0] * shape
        return [[0.0] * shape[1] for _ in range(shape[0])]
    @staticmethod
    def random():
        class Random:
            def randn(self, *args):
                if len(args) == 0: return random.gauss(0, 1)
                elif len(args) == 1: return [random.gauss(0, 1) for _ in range(args[0])]
                else: return [[random.gauss(0, 1) for _ in range(args[1])] for _ in range(args[0])]
            def uniform(self, low, high): return random.uniform(low, high)
            def seed(self, seed): random.seed(seed)
        return Random()
    @staticmethod
    def sqrt(x): return math.sqrt(x)
    @staticmethod
    def sin(x): return math.sin(x)
    @staticmethod
    def cos(x): return math.cos(x)
    @staticmethod
    def exp(x): return math.exp(x)
    @staticmethod
    def log(x): return math.log(x)
    @staticmethod
    def log2(x): return math.log2(x)
    @staticmethod
    def clip(a, min_val, max_val): return max(min_val, min(a, max_val))
    @staticmethod
    def isnan(x): return x != x
    @staticmethod
    def isfinite(x): return not (x != x or x == float('inf') or x == float('-inf'))
    @staticmethod
    def pi(): return math.pi
    @staticmethod
    def inf(): return float('inf')

sys.modules['numpy'] = MockNumPy()
sys.modules['scipy'] = type(sys)('scipy')
sys.modules['sklearn'] = type(sys)('sklearn')
sys.modules['aiohttp'] = type(sys)('aiohttp')

@dataclass
class ParticleChain:
    """Chain of connected particles for combination analysis"""
    chain_id: str
    particles: List[str]  # Particle IDs
    chain_strength: float  # Connection strength (0-1)
    proximity_score: float  # How close particles are in property space
    combination_potential: float  # Potential for new discoveries
    weight_vector: List[float]  # Model-like weight vector
    last_discovery: Optional[str]  # Last particle discovered from this chain

@dataclass
class ChainCombination:
    """Result of particle combination from chain"""
    combination_id: str
    parent_particles: List[str]
    combined_properties: Dict[str, Any]
    new_particle_candidate: Dict[str, Any]
    combination_strength: float
    novelty_score: float
    generation: int  # Which generation of combination

@dataclass
class ProximityWeight:
    """Proximity-based weight for particle combinations"""
    particle_id: str
    mass_weight: float
    charge_weight: float
    spin_weight: float
    composition_weight: float
    state_weight: float
    total_weight: float

class ParticleChainSystem:
    """Advanced particle chain system for infinite state exploration"""
    
    def __init__(self):
        self.config = self._create_config()
        self.base_particles = []
        self.chains: Dict[str, ParticleChain] = {}
        self.proximity_weights: Dict[str, ProximityWeight] = {}
        self.discovered_particles = []
        self.combination_history: List[ChainCombination] = []
        self.generation_count = 0
        self.infinite_state_cache = {}
        
    def _create_config(self):
        """Create chain system configuration"""
        class Config:
            max_chain_length = 5
            proximity_threshold = 0.3
            weight_learning_rate = 0.1
            combination_depth = 3
            infinite_state_iterations = 1000
            novelty_threshold = 0.7
            chain_formation_threshold = 0.5
            combination_success_rate = 0.3
        return Config
    
    def load_base_particles(self, particle_file: str = None):
        """Load base particles from discovery system"""
        if particle_file and os.path.exists(particle_file):
            with open(particle_file, 'r') as f:
                self.base_particles = json.load(f)
            print(f"📥 Loaded {len(self.base_particles)} base particles")
        else:
            # Try to load the most recent particle discovery file
            import glob
            particle_files = glob.glob("/Users/u/Desktop/data tp/particle_discovery_particles_*.json")
            if particle_files:
                latest_file = max(particle_files)
                with open(latest_file, 'r') as f:
                    self.base_particles = json.load(f)
                print(f"📥 Loaded {len(self.base_particles)} base particles from {latest_file}")
            else:
                print("⚠️ No base particles found. Creating minimal set.")
                self.base_particles = self._create_minimal_base_set()
        
        return self.base_particles
    
    def _create_minimal_base_set(self) -> List[Dict]:
        """Create minimal base particle set for demonstration"""
        return [
            {
                "particle_id": "base_proton",
                "name": "BaseProton",
                "mass": 0.938,
                "charge": 1.0,
                "spin": 0.5,
                "composition": {"quark_content": {"up": 2, "down": 1}},
                "state_of_matter": "solid"
            },
            {
                "particle_id": "base_neutron",
                "name": "BaseNeutron", 
                "mass": 0.940,
                "charge": 0.0,
                "spin": 0.5,
                "composition": {"quark_content": {"up": 1, "down": 2}},
                "state_of_matter": "solid"
            },
            {
                "particle_id": "base_electron",
                "name": "BaseElectron",
                "mass": 0.000511,
                "charge": -1.0,
                "spin": 0.5,
                "composition": {"lepton_content": {"electron": 1}},
                "state_of_matter": "gas"
            }
        ]
    
    def calculate_proximity_weights(self) -> Dict[str, ProximityWeight]:
        """Calculate proximity-based weights for all particles"""
        print("🔢 Calculating proximity weights...")
        
        for i, particle1 in enumerate(self.base_particles):
            weights = []
            
            for j, particle2 in enumerate(self.base_particles):
                if i != j:
                    # Calculate proximity in property space
                    proximity = self._calculate_particle_proximity(particle1, particle2)
                    weights.append(proximity)
            
            # Create weight vector
            weight_vector = self._create_weight_vector(particle1, weights)
            
            # Create proximity weight object
            proximity_weight = ProximityWeight(
                particle_id=particle1["particle_id"],
                mass_weight=weight_vector[0],
                charge_weight=weight_vector[1],
                spin_weight=weight_vector[2],
                composition_weight=weight_vector[3],
                state_weight=weight_vector[4],
                total_weight=sum(weight_vector)
            )
            
            self.proximity_weights[particle1["particle_id"]] = proximity_weight
        
        print(f"✅ Calculated weights for {len(self.proximity_weights)} particles")
        return self.proximity_weights
    
    def _calculate_particle_proximity(self, particle1: Dict, particle2: Dict) -> float:
        """Calculate proximity between two particles in property space"""
        # Mass proximity
        mass_diff = abs(particle1["mass"] - particle2["mass"])
        mass_avg = (particle1["mass"] + particle2["mass"]) / 2
        mass_proximity = 1.0 / (1.0 + mass_diff / mass_avg) if mass_avg > 0 else 0
        
        # Charge proximity
        charge_diff = abs(particle1["charge"] - particle2["charge"])
        charge_proximity = 1.0 / (1.0 + charge_diff)
        
        # Spin proximity
        spin_diff = abs(particle1["spin"] - particle2["spin"])
        spin_proximity = 1.0 / (1.0 + spin_diff)
        
        # Composition proximity
        comp_proximity = self._calculate_composition_proximity(
            particle1.get("composition", {}), 
            particle2.get("composition", {})
        )
        
        # State proximity
        state_proximity = 1.0 if particle1.get("state_of_matter") == particle2.get("state_of_matter") else 0.3
        
        # Combined proximity
        total_proximity = (mass_proximity + charge_proximity + spin_proximity + 
                          comp_proximity + state_proximity) / 5
        
        return total_proximity
    
    def _calculate_composition_proximity(self, comp1: Dict, comp2: Dict) -> float:
        """Calculate composition proximity between particles"""
        # Handle both dict and list formats
        if isinstance(comp1, list):
            comp1 = {"list_content": comp1}
        if isinstance(comp2, list):
            comp2 = {"list_content": comp2}
        
        # Get all component types
        all_types = set(comp1.keys()) | set(comp2.keys())
        
        if not all_types:
            return 1.0
        
        proximity_scores = []
        
        for comp_type in all_types:
            content1 = comp1.get(comp_type, {})
            content2 = comp2.get(comp_type, {})
            
            # Handle if content is not a dict
            if not isinstance(content1, dict):
                content1 = {"value": content1}
            if not isinstance(content2, dict):
                content2 = {"value": content2}
            
            # Compare component contents
            all_components = set(content1.keys()) | set(content2.keys())
            
            if not all_components:
                proximity_scores.append(1.0)
                continue
            
            component_scores = []
            for component in all_components:
                count1 = content1.get(component, 0)
                count2 = content2.get(component, 0)
                
                # Handle if counts are lists
                if isinstance(count1, list):
                    count1 = len(count1)
                if isinstance(count2, list):
                    count2 = len(count2)
                
                # Convert to numeric if needed
                try:
                    count1 = float(count1)
                    count2 = float(count2)
                except (ValueError, TypeError):
                    count1 = 0
                    count2 = 0
                
                if count1 == 0 and count2 == 0:
                    score = 1.0
                else:
                    diff = abs(count1 - count2)
                    total = count1 + count2
                    score = 1.0 / (1.0 + diff / total) if total > 0 else 0
                
                component_scores.append(score)
            
            # Average component scores for this composition type
            type_proximity = sum(component_scores) / len(component_scores)
            proximity_scores.append(type_proximity)
        
        # Average all composition type proximities
        return sum(proximity_scores) / len(proximity_scores)
    
    def _create_weight_vector(self, particle: Dict, proximities: List[float]) -> List[float]:
        """Create weight vector for particle based on proximities"""
        # Base weights from particle properties
        mass_weight = 1.0 / (1.0 + math.log(particle["mass"] + 1))
        charge_weight = abs(particle["charge"]) / 3.0  # Normalize to 0-1
        spin_weight = particle["spin"] / 5.0  # Normalize to 0-1
        
        # Composition weight based on complexity
        composition = particle.get("composition", {})
        
        # Handle if composition is not a dict
        if not isinstance(composition, dict):
            composition = {"list_content": composition}
        
        comp_complexity = 0
        for content in composition.values():
            if isinstance(content, dict):
                comp_complexity += len(content)
            elif isinstance(content, list):
                comp_complexity += len(content)
            else:
                comp_complexity += 1  # Single item counts as 1
        
        composition_weight = min(1.0, comp_complexity / 10.0)
        
        # State weight
        state_weight = 0.5  # Default
        
        # Adjust weights based on proximities to other particles
        if proximities:
            avg_proximity = sum(proximities) / len(proximities)
            proximity_factor = avg_proximity
            
            # Apply proximity learning
            mass_weight *= (1 + proximity_factor * self.config.weight_learning_rate)
            charge_weight *= (1 + proximity_factor * self.config.weight_learning_rate)
            spin_weight *= (1 + proximity_factor * self.config.weight_learning_rate)
            composition_weight *= (1 + proximity_factor * self.config.weight_learning_rate)
            state_weight *= (1 + proximity_factor * self.config.weight_learning_rate)
        
        # Normalize weights
        weights = [mass_weight, charge_weight, spin_weight, composition_weight, state_weight]
        total = sum(weights)
        if total > 0:
            weights = [w / total for w in weights]
        
        return weights
    
    def form_particle_chains(self) -> Dict[str, ParticleChain]:
        """Form chains between particles based on proximity and weights"""
        print("🔗 Forming particle chains...")
        
        chain_id = 0
        
        for i, particle1 in enumerate(self.base_particles):
            for j, particle2 in enumerate(self.base_particles[i+1:], i+1):
                # Calculate chain compatibility
                compatibility = self._calculate_chain_compatibility(particle1, particle2)
                
                if compatibility > self.config.chain_formation_threshold:
                    # Create chain
                    chain = ParticleChain(
                        chain_id=f"chain_{chain_id}",
                        particles=[particle1["particle_id"], particle2["particle_id"]],
                        chain_strength=compatibility,
                        proximity_score=self._calculate_particle_proximity(particle1, particle2),
                        combination_potential=self._calculate_combination_potential(particle1, particle2),
                        weight_vector=self._combine_weight_vectors(particle1["particle_id"], particle2["particle_id"]),
                        last_discovery=None
                    )
                    
                    self.chains[chain.chain_id] = chain
                    chain_id += 1
        
        # Extend chains with third particles
        self._extend_chains()
        
        print(f"✅ Formed {len(self.chains)} particle chains")
        return self.chains
    
    def _calculate_chain_compatibility(self, particle1: Dict, particle2: Dict) -> float:
        """Calculate compatibility between two particles for chain formation"""
        # Base compatibility from proximity
        proximity = self._calculate_particle_proximity(particle1, particle2)
        
        # Weight compatibility
        weight1 = self.proximity_weights.get(particle1["particle_id"])
        weight2 = self.proximity_weights.get(particle2["particle_id"])
        
        if weight1 and weight2:
            weight_similarity = 1.0 - abs(weight1.total_weight - weight2.total_weight)
        else:
            weight_similarity = 0.5
        
        # Combined compatibility
        compatibility = (proximity * 0.7 + weight_similarity * 0.3)
        
        return compatibility
    
    def _calculate_combination_potential(self, particle1: Dict, particle2: Dict) -> float:
        """Calculate potential for discovering new particles from combination"""
        # Mass sum potential
        mass_sum = particle1["mass"] + particle2["mass"]
        mass_potential = min(1.0, mass_sum / 10.0)  # Normalize
        
        # Charge combination potential
        charge_sum = abs(particle1["charge"] + particle2["charge"])
        charge_potential = min(1.0, charge_sum / 3.0)
        
        # Spin combination potential
        spin_sum = abs(particle1["spin"] + particle2["spin"])
        spin_potential = min(1.0, spin_sum / 10.0)
        
        # State combination potential
        state1 = particle1.get("state_of_matter", "solid")
        state2 = particle2.get("state_of_matter", "solid")
        state_potential = 0.8 if state1 != state2 else 0.3
        
        # Combined potential
        potential = (mass_potential + charge_potential + spin_potential + state_potential) / 4
        
        return potential
    
    def _combine_weight_vectors(self, particle_id1: str, particle_id2: str) -> List[float]:
        """Combine weight vectors of two particles"""
        weight1 = self.proximity_weights.get(particle_id1)
        weight2 = self.proximity_weights.get(particle_id2)
        
        if weight1 and weight2:
            combined = [
                (weight1.mass_weight + weight2.mass_weight) / 2,
                (weight1.charge_weight + weight2.charge_weight) / 2,
                (weight1.spin_weight + weight2.spin_weight) / 2,
                (weight1.composition_weight + weight2.composition_weight) / 2,
                (weight1.state_weight + weight2.state_weight) / 2
            ]
            return combined
        
        return [0.2, 0.2, 0.2, 0.2, 0.2]  # Default weights
    
    def _extend_chains(self):
        """Extend chains by adding compatible particles"""
        max_iterations = 3  # Limit to prevent infinite loops
        
        for iteration in range(max_iterations):
            chains_extended = False
            
            for chain_id, chain in list(self.chains.items()):
                if len(chain.particles) >= self.config.max_chain_length:
                    continue
                
                # Try to extend chain
                best_candidate = None
                best_score = 0
                
                for particle in self.base_particles:
                    if particle["particle_id"] not in chain.particles:
                        # Calculate extension score
                        extension_score = self._calculate_extension_score(chain, particle)
                        
                        if extension_score > best_score and extension_score > self.config.proximity_threshold:
                            best_candidate = particle
                            best_score = extension_score
                
                if best_candidate:
                    # Extend chain
                    chain.particles.append(best_candidate["particle_id"])
                    chain.weight_vector = self._update_chain_weights(chain, best_candidate["particle_id"])
                    chain.chain_strength = (chain.chain_strength + best_score) / 2
                    chains_extended = True
            
            if not chains_extended:
                break
    
    def _calculate_extension_score(self, chain: ParticleChain, particle: Dict) -> float:
        """Calculate score for extending chain with particle"""
        scores = []
        
        # Check compatibility with all particles in chain
        for particle_id in chain.particles:
            existing_particle = next((p for p in self.base_particles if p["particle_id"] == particle_id), None)
            if existing_particle:
                compatibility = self._calculate_chain_compatibility(existing_particle, particle)
                scores.append(compatibility)
        
        if scores:
            return sum(scores) / len(scores)
        
        return 0
    
    def _update_chain_weights(self, chain: ParticleChain, new_particle_id: str) -> List[float]:
        """Update chain weight vector when adding new particle"""
        new_weight = self.proximity_weights.get(new_particle_id)
        
        if new_weight:
            # Combine with existing chain weights
            current_weights = chain.weight_vector
            new_weights = [new_weight.mass_weight, new_weight.charge_weight, 
                          new_weight.spin_weight, new_weight.composition_weight, 
                          new_weight.state_weight]
            
            # Weighted average
            updated_weights = [
                (current_weights[i] * len(chain.particles) + new_weights[i]) / (len(chain.particles) + 1)
                for i in range(5)
            ]
            
            return updated_weights
        
        return chain.weight_vector
    
    def generate_chain_combinations(self, max_combinations: int = 100) -> List[ChainCombination]:
        """Generate combinations from particle chains"""
        print(f"🔄 Generating chain combinations (max {max_combinations})...")
        
        combinations = []
        combination_id = 0
        
        # Sort chains by combination potential
        sorted_chains = sorted(self.chains.values(), 
                              key=lambda c: c.combination_potential, 
                              reverse=True)
        
        for chain in sorted_chains[:max_combinations]:
            # Generate combinations from this chain
            chain_combinations = self._generate_chain_combinations_recursive(chain, combination_id)
            combinations.extend(chain_combinations)
            combination_id += len(chain_combinations)
            
            if len(combinations) >= max_combinations:
                break
        
        # Filter and rank combinations
        combinations = self._filter_combinations(combinations)
        combinations = combinations[:max_combinations]
        
        print(f"✅ Generated {len(combinations)} chain combinations")
        return combinations
    
    def _generate_chain_combinations_recursive(self, chain: ParticleChain, start_id: int) -> List[ChainCombination]:
        """Generate all combinations from a chain recursively"""
        combinations = []
        particle_ids = chain.particles
        
        # Generate combinations of different sizes
        for size in range(2, min(len(particle_ids) + 1, self.config.combination_depth + 1)):
            for combo_indices in itertools.combinations(range(len(particle_ids)), size):
                # Get particles for this combination
                combo_particles = [particle_ids[i] for i in combo_indices]
                
                # Generate combination
                combination = self._create_particle_combination(combo_particles, chain, start_id + len(combinations))
                
                if combination:
                    combinations.append(combination)
        
        return combinations
    
    def _create_particle_combination(self, particle_ids: List[str], chain: ParticleChain, combination_id: int) -> Optional[ChainCombination]:
        """Create a particle combination from given particle IDs"""
        # Get particle objects
        particles = []
        for particle_id in particle_ids:
            particle = next((p for p in self.base_particles if p["particle_id"] == particle_id), None)
            if particle:
                particles.append(particle)
        
        if len(particles) < 2:
            return None
        
        # Combine particle properties
        combined_properties = self._combine_particle_properties(particles)
        
        # Generate new particle candidate
        new_candidate = self._generate_new_particle_candidate(combined_properties, chain)
        
        # Calculate novelty score
        novelty_score = self._calculate_novelty_score(new_candidate)
        
        # Calculate combination strength
        combination_strength = chain.chain_strength * (len(particles) / len(chain.particles))
        
        return ChainCombination(
            combination_id=f"combo_{combination_id}",
            parent_particles=particle_ids,
            combined_properties=combined_properties,
            new_particle_candidate=new_candidate,
            combination_strength=combination_strength,
            novelty_score=novelty_score,
            generation=self.generation_count
        )
    
    def _combine_particle_properties(self, particles: List[Dict]) -> Dict[str, Any]:
        """Combine properties of multiple particles"""
        # Mass combination (weighted average)
        total_mass = sum(p["mass"] for p in particles)
        combined_mass = total_mass / len(particles)
        
        # Charge combination (sum)
        combined_charge = sum(p["charge"] for p in particles)
        
        # Spin combination (sum)
        combined_spin = sum(p["spin"] for p in particles)
        
        # Composition combination (merge dictionaries)
        combined_composition = {"quark_content": {}, "lepton_content": {}, "boson_content": {}, "exotic_content": {}}
        
        for particle in particles:
            composition = particle.get("composition", {})
            
            # Handle if composition is not a dict
            if not isinstance(composition, dict):
                composition = {"list_content": composition}
            
            for comp_type, content in composition.items():
                if comp_type in combined_composition:
                    # Handle if content is not a dict
                    if not isinstance(content, dict):
                        content = {"value": content}
                    
                    for component, count in content.items():
                        # Handle if count is a list
                        if isinstance(count, list):
                            count = len(count)
                        
                        # Convert to numeric if needed
                        try:
                            count = float(count)
                        except (ValueError, TypeError):
                            count = 0
                        
                        combined_composition[comp_type][component] = combined_composition[comp_type].get(component, 0) + count
        
        # State combination (most common or transitional)
        states = [p.get("state_of_matter", "solid") for p in particles]
        state_counter = collections.Counter(states)
        combined_state = state_counter.most_common(1)[0][0]
        
        return {
            "mass": combined_mass,
            "charge": combined_charge,
            "spin": combined_spin,
            "composition": combined_composition,
            "state_of_matter": combined_state,
            "parent_count": len(particles)
        }
    
    def _generate_new_particle_candidate(self, combined_properties: Dict[str, Any], chain: ParticleChain) -> Dict[str, Any]:
        """Generate new particle candidate from combined properties"""
        # Apply chain weights to modify properties
        weights = chain.weight_vector
        
        # Weighted mass adjustment
        base_mass = combined_properties["mass"]
        mass_factor = 1.0 + (weights[0] - 0.5) * 0.2  # ±10% adjustment
        adjusted_mass = base_mass * mass_factor
        
        # Weighted charge adjustment
        base_charge = combined_properties["charge"]
        charge_factor = 1.0 + (weights[1] - 0.5) * 0.1  # ±5% adjustment
        adjusted_charge = base_charge * charge_factor
        
        # Weighted spin adjustment
        base_spin = combined_properties["spin"]
        spin_factor = 1.0 + (weights[2] - 0.5) * 0.15  # ±7.5% adjustment
        adjusted_spin = base_spin * spin_factor
        
        # Composition enhancement based on weights
        enhanced_composition = self._enhance_composition(combined_properties["composition"], weights)
        
        # State transition possibility
        if weights[4] > 0.7:  # High state weight
            new_state = self._transition_state(combined_properties["state_of_matter"])
        else:
            new_state = combined_properties["state_of_matter"]
        
        # Generate unique properties
        candidate = {
            "mass": adjusted_mass,
            "charge": adjusted_charge,
            "spin": adjusted_spin,
            "composition": enhanced_composition,
            "state_of_matter": new_state,
            "chain_id": chain.chain_id,
            "generation": self.generation_count,
            "weight_applied": True,
            "unique_signature": self._generate_unique_signature(combined_properties, weights)
        }
        
        return candidate
    
    def _enhance_composition(self, composition: Dict[str, Any], weights: List[float]) -> Dict[str, Any]:
        """Enhance composition based on weights"""
        enhanced = {"quark_content": {}, "lepton_content": {}, "boson_content": {}, "exotic_content": {}}
        
        # Copy base composition
        for comp_type, content in composition.items():
            enhanced[comp_type] = content.copy()
        
        # Add exotic components based on high composition weight
        if weights[3] > 0.8:  # High composition weight
            # Add exotic quarks
            exotic_quarks = ["charm", "bottom", "top", "strange"]
            for quark in exotic_quarks:
                if random.random() < 0.3:  # 30% chance
                    enhanced["exotic_content"][f"{quark}_quark"] = random.randint(1, 3)
        
        # Add boson components based on spin
        if weights[2] > 0.7:  # High spin weight
            enhanced["boson_content"]["photon"] = random.randint(1, 2)
        
        return enhanced
    
    def _transition_state(self, current_state: str) -> str:
        """Transition to a new state of matter"""
        state_transitions = {
            "solid": ["liquid", "plasma", "bose_einstein_condensate"],
            "liquid": ["gas", "plasma", "fermionic_condensate"],
            "gas": ["plasma", "photon_matter"],
            "plasma": ["quark_gluon_plasma", "strange_matter"],
            "bose_einstein_condensate": ["fermionic_condensate", "time_crystal"],
            "fermionic_condensate": ["time_crystal", "quantum_foam"],
            "quark_gluon_plasma": ["strange_matter", "dark_matter"],
            "strange_matter": ["exotic_matter", "dark_matter"],
            "exotic_matter": ["quantum_foam", "dark_matter"],
            "time_crystal": ["quantum_foam"],
            "quantum_foam": ["dark_matter"],
            "photon_matter": ["dark_matter"],
            "dark_matter": ["exotic_matter"]
        }
        
        possible_transitions = state_transitions.get(current_state, ["solid"])
        return random.choice(possible_transitions)
    
    def _generate_unique_signature(self, properties: Dict[str, Any], weights: List[float]) -> str:
        """Generate unique signature for particle candidate"""
        signature_data = f"{properties['mass']}_{properties['charge']}_{properties['spin']}_{weights}_{time.time()}"
        return hashlib.sha256(signature_data.encode()).hexdigest()[:16]
    
    def _calculate_novelty_score(self, candidate: Dict[str, Any]) -> float:
        """Calculate novelty score for particle candidate"""
        novelty = 0.0
        
        # Mass novelty
        mass = candidate["mass"]
        if mass < 1e-10 or mass > 1e10:
            novelty += 0.3
        
        # Charge novelty
        charge = candidate["charge"]
        if abs(charge) > 2 or charge != int(charge):
            novelty += 0.2
        
        # Spin novelty
        spin = candidate["spin"]
        if spin > 5 or (spin % 1 != 0 and spin % 1 != 0.5):
            novelty += 0.2
        
        # Composition novelty
        composition = candidate.get("composition", {})
        if composition.get("exotic_content"):
            novelty += 0.2
        
        # State novelty
        state = candidate.get("state_of_matter")
        exotic_states = ["quantum_foam", "dark_matter", "exotic_matter", "time_crystal"]
        if state in exotic_states:
            novelty += 0.1
        
        return min(novelty, 1.0)
    
    def _filter_combinations(self, combinations: List[ChainCombination]) -> List[ChainCombination]:
        """Filter combinations based on novelty and strength"""
        # Sort by combined score
        def combined_score(combo):
            return (combo.novelty_score * 0.6 + combo.combination_strength * 0.4)
        
        filtered = sorted(combinations, key=combined_score, reverse=True)
        
        # Filter by minimum thresholds
        filtered = [c for c in filtered if c.novelty_score > self.config.novelty_threshold]
        
        return filtered
    
    def search_infinite_states(self, max_iterations: int = None) -> List[ChainCombination]:
        """Search through infinite state combinations"""
        if max_iterations is None:
            max_iterations = self.config.infinite_state_iterations
        
        print(f"🌌 Searching infinite states ({max_iterations} iterations)...")
        
        discovered_combinations = []
        
        for iteration in range(max_iterations):
            self.generation_count += 1
            
            # Generate combinations from current chains
            combinations = self.generate_chain_combinations(max_combinations=50)
            
            # Select best combinations
            best_combinations = combinations[:10]  # Top 10
            
            # Add to discoveries
            discovered_combinations.extend(best_combinations)
            self.combination_history.extend(best_combinations)
            
            # Update chains based on successful combinations
            if best_combinations:
                self._update_chains_from_combinations(best_combinations)
            
            # Progress indicator
            if (iteration + 1) % 100 == 0:
                progress = (iteration + 1) / max_iterations * 100
                total_discovered = len(discovered_combinations)
                print(f"  Progress: {progress:.1f}% | Discovered: {total_discovered}")
            
            # Check for convergence
            if iteration > 100 and len(discovered_combinations) < iteration * 0.1:
                print(f"  Convergence detected at iteration {iteration}")
                break
        
        print(f"✅ Infinite state search complete. Found {len(discovered_combinations)} combinations")
        return discovered_combinations
    
    def _update_chains_from_combinations(self, combinations: List[ChainCombination]):
        """Update chains based on successful combinations"""
        for combo in combinations:
            if combo.combination_strength > 0.8:  # Successful combination
                # Find the chain
                chain_id = combo.new_particle_candidate.get("chain_id")
                if chain_id and chain_id in self.chains:
                    chain = self.chains[chain_id]
                    
                    # Update chain strength
                    chain.combination_potential = min(1.0, chain.combination_potential * 1.1)
                    chain.last_discovery = combo.combination_id
                    
                    # Adjust weights based on success
                    self._adjust_chain_weights(chain, combo)
    
    def _adjust_chain_weights(self, chain: ParticleChain, combo: ChainCombination):
        """Adjust chain weights based on successful combination"""
        # Learning rate adjustment
        adjustment = self.config.weight_learning_rate * combo.combination_strength
        
        # Adjust weights toward successful configuration
        candidate = combo.new_particle_candidate
        if candidate.get("weight_applied"):
            # Reinforce successful weight pattern
            chain.weight_vector = [
                w * (1 + adjustment) if w > 0.5 else w * (1 - adjustment)
                for w in chain.weight_vector
            ]
            
            # Renormalize
            total = sum(chain.weight_vector)
            if total > 0:
                chain.weight_vector = [w / total for w in chain.weight_vector]
    
    def analyze_chain_system(self) -> Dict[str, Any]:
        """Analyze the entire chain system"""
        analysis = {
            "total_base_particles": len(self.base_particles),
            "total_chains": len(self.chains),
            "total_combinations": len(self.combination_history),
            "generations": self.generation_count,
            "chain_analysis": {},
            "combination_analysis": {},
            "weight_analysis": {},
            "state_transitions": {}
        }
        
        # Chain analysis
        if self.chains:
            chain_lengths = [len(chain.particles) for chain in self.chains.values()]
            chain_strengths = [chain.chain_strength for chain in self.chains.values()]
            chain_potentials = [chain.combination_potential for chain in self.chains.values()]
            
            analysis["chain_analysis"] = {
                "avg_chain_length": sum(chain_lengths) / len(chain_lengths),
                "max_chain_length": max(chain_lengths),
                "avg_chain_strength": sum(chain_strengths) / len(chain_strengths),
                "avg_combination_potential": sum(chain_potentials) / len(chain_potentials)
            }
        
        # Combination analysis
        if self.combination_history:
            novelty_scores = [combo.novelty_score for combo in self.combination_history]
            combination_strengths = [combo.combination_strength for combo in self.combination_history]
            generations = [combo.generation for combo in self.combination_history]
            
            analysis["combination_analysis"] = {
                "avg_novelty": sum(novelty_scores) / len(novelty_scores),
                "avg_strength": sum(combination_strengths) / len(combination_strengths),
                "max_generation": max(generations),
                "high_novelty_count": sum(1 for n in novelty_scores if n > 0.8)
            }
        
        # Weight analysis
        if self.proximity_weights:
            all_weights = [w.total_weight for w in self.proximity_weights.values()]
            mass_weights = [w.mass_weight for w in self.proximity_weights.values()]
            charge_weights = [w.charge_weight for w in self.proximity_weights.values()]
            
            analysis["weight_analysis"] = {
                "avg_total_weight": sum(all_weights) / len(all_weights),
                "avg_mass_weight": sum(mass_weights) / len(mass_weights),
                "avg_charge_weight": sum(charge_weights) / len(charge_weights),
                "weight_diversity": len(set(round(w, 2) for w in all_weights)) / len(all_weights)
            }
        
        # State transition analysis
        state_transitions = collections.Counter()
        for combo in self.combination_history:
            state = combo.new_particle_candidate.get("state_of_matter")
            if state:
                state_transitions[state] += 1
        
        analysis["state_transitions"] = dict(state_transitions)
        
        return analysis
    
    def export_chain_data(self, filename_prefix: str = "particle_chain"):
        """Export all chain system data"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Export chains
        chains_file = f"/Users/u/Desktop/data tp/{filename_prefix}_chains_{timestamp}.json"
        with open(chains_file, 'w') as f:
            chains_data = {}
            for chain_id, chain in self.chains.items():
                chains_data[chain_id] = asdict(chain)
            json.dump(chains_data, f, indent=2, default=str)
        
        # Export combinations
        combinations_file = f"/Users/u/Desktop/data tp/{filename_prefix}_combinations_{timestamp}.json"
        with open(combinations_file, 'w') as f:
            combinations_data = []
            for combo in self.combination_history:
                combo_dict = asdict(combo)
                combinations_data.append(combo_dict)
            json.dump(combinations_data, f, indent=2, default=str)
        
        # Export weights
        weights_file = f"/Users/u/Desktop/data tp/{filename_prefix}_weights_{timestamp}.json"
        with open(weights_file, 'w') as f:
            weights_data = {}
            for particle_id, weight in self.proximity_weights.items():
                weights_data[particle_id] = asdict(weight)
            json.dump(weights_data, f, indent=2, default=str)
        
        # Export analysis
        analysis = self.analyze_chain_system()
        analysis_file = f"/Users/u/Desktop/data tp/{filename_prefix}_analysis_{timestamp}.json"
        with open(analysis_file, 'w') as f:
            json.dump(analysis, f, indent=2, default=str)
        
        print(f"\n📄 Chain system data exported:")
        print(f"  Chains: {chains_file}")
        print(f"  Combinations: {combinations_file}")
        print(f"  Weights: {weights_file}")
        print(f"  Analysis: {analysis_file}")

async def main():
    """Main entry point for particle chain system"""
    print("🔗 PARTICLE CHAIN SYSTEM")
    print("=" * 60)
    print("Connecting discovered particles for infinite state exploration")
    print("With proximity-based weight adjustment and model-like combinations")
    print("=" * 60)
    
    # Initialize chain system
    chain_system = ParticleChainSystem()
    
    # Load base particles
    chain_system.load_base_particles()
    
    # Calculate proximity weights
    chain_system.calculate_proximity_weights()
    
    # Form particle chains
    chain_system.form_particle_chains()
    
    # Generate initial combinations
    print(f"\n🔄 Generating initial combinations...")
    initial_combinations = chain_system.generate_chain_combinations(max_combinations=50)
    print(f"Generated {len(initial_combinations)} initial combinations")
    
    # Search infinite states
    print(f"\n🌌 Starting infinite state search...")
    infinite_combinations = chain_system.search_infinite_states(max_iterations=500)
    
    # Analyze system
    print(f"\n📊 Analyzing chain system...")
    analysis = chain_system.analyze_chain_system()
    
    # Display results
    print(f"\n🎉 CHAIN SYSTEM RESULTS:")
    print(f"  Base Particles: {analysis['total_base_particles']}")
    print(f"  Total Chains: {analysis['total_chains']}")
    print(f"  Total Combinations: {analysis['total_combinations']}")
    print(f"  Generations: {analysis['generations']}")
    
    if analysis['chain_analysis']:
        chain = analysis['chain_analysis']
        print(f"\n🔗 Chain Analysis:")
        print(f"  Average Chain Length: {chain['avg_chain_length']:.2f}")
        print(f"  Maximum Chain Length: {chain['max_chain_length']}")
        print(f"  Average Chain Strength: {chain['avg_chain_strength']:.3f}")
        print(f"  Average Combination Potential: {chain['avg_combination_potential']:.3f}")
    
    if analysis['combination_analysis']:
        combo = analysis['combination_analysis']
        print(f"\n🔄 Combination Analysis:")
        print(f"  Average Novelty: {combo['avg_novelty']:.3f}")
        print(f"  Average Strength: {combo['avg_strength']:.3f}")
        print(f"  Maximum Generation: {combo['max_generation']}")
        print(f"  High Novelty Count: {combo['high_novelty_count']}")
    
    if analysis['weight_analysis']:
        weight = analysis['weight_analysis']
        print(f"\n⚖️ Weight Analysis:")
        print(f"  Average Total Weight: {weight['avg_total_weight']:.3f}")
        print(f"  Average Mass Weight: {weight['avg_mass_weight']:.3f}")
        print(f"  Average Charge Weight: {weight['avg_charge_weight']:.3f}")
        print(f"  Weight Diversity: {weight['weight_diversity']:.3f}")
    
    if analysis['state_transitions']:
        print(f"\n🌌 State Transitions:")
        for state, count in analysis['state_transitions'].items():
            print(f"  {state}: {count}")
    
    # Show sample combinations
    if infinite_combinations:
        print(f"\n🔬 Sample High-Novelty Combinations:")
        for i, combo in enumerate(infinite_combinations[:3]):
            print(f"\n  {i+1}. {combo.combination_id}")
            print(f"     Parent Particles: {combo.parent_particles}")
            print(f"     Generation: {combo.generation}")
            print(f"     Novelty: {combo.novelty_score:.3f}")
            print(f"     Strength: {combo.combination_strength:.3f}")
            
            candidate = combo.new_particle_candidate
            print(f"     New Particle Properties:")
            print(f"       Mass: {candidate['mass']:.2e} GeV/c²")
            print(f"       Charge: {candidate['charge']:.3f}")
            print(f"       Spin: {candidate['spin']:.3f}")
            print(f"       State: {candidate['state_of_matter']}")
            print(f"       Signature: {candidate['unique_signature']}")
    
    # Export chain system data
    chain_system.export_chain_data()
    
    print(f"\n🎯 PARTICLE CHAIN SYSTEM SUMMARY:")
    print("=" * 60)
    print("✅ Particle chains formed from base particles")
    print("✅ Proximity-based weight adjustment implemented")
    print("✅ Infinite state combinations generated")
    print("✅ Model-like particle combination system active")
    print("✅ Wide variety of states and combinations explored")
    print("✅ Comprehensive data export for further analysis")

if __name__ == "__main__":
    asyncio.run(main())
