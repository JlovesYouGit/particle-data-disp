"""
Superposition Manager Module
Manages superposition states and vector search for particle quantum states
"""

import numpy as np
from typing import Dict, List, Tuple, Optional, Any
import logging
from dataclasses import dataclass
import json
import math
from scipy.spatial.distance import cdist
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

logger = logging.getLogger(__name__)

@dataclass
class SuperpositionState:
    """Represents a quantum superposition state"""
    particle_id: int
    states: List[float]  # Probability amplitudes
    coherence: float  # Coherence measure (0-1)
    entanglement_partners: List[int]  # Entangled particle IDs
    phase: float  # Quantum phase
    energy_level: float  # Energy level of the state

@dataclass
class VectorSearchConfig:
    """Configuration for vector search operations"""
    dimensions: int = 3
    max_results: int = 10
    similarity_threshold: float = 0.8
    enable_clustering: bool = True
    num_clusters: int = 5

class SuperpositionManager:
    """Manages particle superposition states and vector search operations"""
    
    def __init__(self, config):
        self.config = config
        self.search_config = VectorSearchConfig()
        self.superposition_states: Dict[int, SuperpositionState] = {}
        self.state_vectors: Dict[int, np.ndarray] = {}
        self.vector_index: List[np.ndarray] = []
        self.particle_index_map: List[int] = []
        self.pca_model: Optional[PCA] = None
        self.kmeans_model: Optional[KMeans] = None
        
    def extract_superpositions(self, particles: List) -> List[Dict]:
        """Extract superposition states from particles"""
        superpositions = []
        
        for particle in particles:
            # Calculate quantum state based on particle properties
            superposition = self._calculate_particle_superposition(particle)
            
            if superposition:
                self.superposition_states[particle.id] = superposition
                self.state_vectors[particle.id] = self._create_state_vector(superposition)
                
                # Convert to dictionary for output
                superposition_dict = {
                    'particle_id': superposition.particle_id,
                    'states': superposition.states,
                    'coherence': superposition.coherence,
                    'entanglement_partners': superposition.entanglement_partners,
                    'phase': superposition.phase,
                    'energy_level': superposition.energy_level
                }
                superpositions.append(superposition_dict)
                
        # Update vector index
        self._update_vector_index()
        
        return superpositions
    
    def _calculate_particle_superposition(self, particle) -> Optional[SuperpositionState]:
        """Calculate superposition state for a single particle"""
        try:
            # Extract quantum properties from classical particle state
            momentum = particle.mass * np.linalg.norm(particle.velocity)
            position_magnitude = np.linalg.norm(particle.position)
            
            # Calculate de Broglie wavelength
            h_bar = 1.054571817e-34  # Reduced Planck constant
            if momentum > 0:
                de_broglie_wavelength = h_bar / momentum
            else:
                de_broglie_wavelength = float('inf')
                
            # Create quantum state amplitudes based on particle properties
            # Use 3 basis states: ground, excited, superposition
            ground_prob = self._calculate_ground_state_probability(particle, position_magnitude)
            excited_prob = self._calculate_excited_state_probability(particle, momentum)
            super_prob = 1.0 - ground_prob - excited_prob
            
            # Ensure probabilities are valid
            super_prob = max(0, super_prob)
            
            # Normalize probabilities
            total_prob = ground_prob + excited_prob + super_prob
            if total_prob > 0:
                ground_prob /= total_prob
                excited_prob /= total_prob
                super_prob /= total_prob
            else:
                ground_prob, excited_prob, super_prob = 1.0, 0.0, 0.0
                
            states = [ground_prob, excited_prob, super_prob]
            
            # Calculate coherence based on velocity consistency
            coherence = self._calculate_coherence(particle)
            
            # Find entanglement partners based on proximity and similarity
            entanglement_partners = self._find_entanglement_partners(particle)
            
            # Calculate quantum phase based on position and momentum
            phase = self._calculate_quantum_phase(particle, momentum, position_magnitude)
            
            # Calculate energy level
            energy_level = 0.5 * particle.mass * np.dot(particle.velocity, particle.velocity)
            
            return SuperpositionState(
                particle_id=particle.id,
                states=states,
                coherence=coherence,
                entanglement_partners=entanglement_partners,
                phase=phase,
                energy_level=energy_level
            )
            
        except Exception as e:
            logger.error(f"Error calculating superposition for particle {particle.id}: {e}")
            return None
    
    def _calculate_ground_state_probability(self, particle, position_magnitude: float) -> float:
        """Calculate probability of particle being in ground state"""
        # Lower velocity and closer to origin increases ground state probability
        velocity_factor = 1.0 / (1.0 + np.linalg.norm(particle.velocity) / 100.0)
        position_factor = 1.0 / (1.0 + position_magnitude / self.config.space_scale)
        
        return velocity_factor * position_factor
    
    def _calculate_excited_state_probability(self, particle, momentum: float) -> float:
        """Calculate probability of particle being in excited state"""
        # Higher momentum increases excited state probability
        momentum_factor = min(1.0, momentum / (particle.mass * 1000.0))
        
        # Higher energy increases excited state probability
        kinetic_energy = 0.5 * particle.mass * np.dot(particle.velocity, particle.velocity)
        energy_factor = min(1.0, kinetic_energy / (particle.mass * 100000.0))
        
        return (momentum_factor + energy_factor) / 2.0
    
    def _calculate_coherence(self, particle) -> float:
        """Calculate quantum coherence of particle"""
        if len(particle.trajectory) < 2:
            return 0.5  # Default coherence for new particles
            
        # Calculate velocity consistency along trajectory
        velocities = []
        for i in range(1, len(particle.trajectory)):
            if i < len(particle.trajectory):
                displacement = particle.trajectory[i] - particle.trajectory[i-1]
                velocities.append(np.linalg.norm(displacement))
                
        if not velocities:
            return 0.5
            
        # Coherence based on velocity variance
        velocity_std = np.std(velocities)
        velocity_mean = np.mean(velocities)
        
        if velocity_mean > 0:
            coherence = 1.0 / (1.0 + velocity_std / velocity_mean)
        else:
            coherence = 0.5
            
        return np.clip(coherence, 0.0, 1.0)
    
    def _find_entanglement_partners(self, particle) -> List[int]:
        """Find entangled particles based on proximity and state similarity"""
        partners = []
        
        # Check proximity to other particles
        for other_id, other_state in self.superposition_states.items():
            if other_id == particle.id:
                continue
                
            # Find corresponding particle (simplified - in real implementation would need particle reference)
            # For now, use distance-based entanglement
            distance_factor = np.random.random()  # Placeholder
            
            if distance_factor < 0.1:  # 10% chance of entanglement
                partners.append(other_id)
                
        return partners[:3]  # Limit to 3 partners
    
    def _calculate_quantum_phase(self, particle, momentum: float, position_magnitude: float) -> float:
        """Calculate quantum phase based on particle properties"""
        # Phase based on action integral S = ∫p·dx
        # Simplified: phase = (momentum * position) / ħ
        h_bar = 1.054571817e-34
        
        if momentum > 0 and position_magnitude > 0:
            action = momentum * position_magnitude
            phase = (action / h_bar) % (2 * math.pi)
        else:
            phase = 0.0
            
        return phase
    
    def _create_state_vector(self, superposition: SuperpositionState) -> np.ndarray:
        """Create vector representation of superposition state"""
        # Combine all state properties into a single vector
        vector = np.array([
            superposition.states[0],  # Ground state probability
            superposition.states[1],  # Excited state probability
            superposition.states[2],  # Superposition probability
            superposition.coherence,
            superposition.phase,
            superposition.energy_level,
            len(superposition.entanglement_partners)
        ])
        
        return vector
    
    def _update_vector_index(self):
        """Update vector search index"""
        if not self.state_vectors:
            self.vector_index = []
            self.particle_index_map = []
            return
            
        # Collect all state vectors
        vectors = []
        particle_ids = []
        
        for particle_id, vector in self.state_vectors.items():
            vectors.append(vector)
            particle_ids.append(particle_id)
            
        self.vector_index = np.array(vectors)
        self.particle_index_map = particle_ids
        
        # Update PCA model for dimensionality reduction
        if len(vectors) >= 5:
            self.pca_model = PCA(n_components=min(3, len(vectors[0])))
            self.pca_model.fit(vectors)
            
        # Update clustering model
        if self.search_config.enable_clustering and len(vectors) >= self.search_config.num_clusters:
            self.kmeans_model = KMeans(n_clusters=self.search_config.num_clusters, random_state=42)
            self.kmeans_model.fit(vectors)
    
    def vector_search(self, query_vector: np.ndarray, max_results: Optional[int] = None) -> List[Tuple[int, float]]:
        """Perform vector similarity search"""
        if len(self.vector_index) == 0:
            return []
            
        max_results = max_results or self.search_config.max_results
        
        # Apply PCA if available
        if self.pca_model is not None:
            query_reduced = self.pca_model.transform(query_vector.reshape(1, -1))
            index_reduced = self.pca_model.transform(self.vector_index)
        else:
            query_reduced = query_vector.reshape(1, -1)
            index_reduced = self.vector_index
            
        # Calculate similarities
        similarities = cdist(query_reduced, index_reduced, metric='cosine')[0]
        
        # Get top results
        top_indices = np.argsort(similarities)[:max_results]
        
        results = []
        for idx in top_indices:
            particle_id = self.particle_index_map[idx]
            similarity = 1.0 - similarities[idx]  # Convert distance to similarity
            
            if similarity >= self.search_config.similarity_threshold:
                results.append((particle_id, similarity))
                
        return results
    
    def find_similar_states(self, particle_id: int, max_results: int = 5) -> List[Tuple[int, float]]:
        """Find particles with similar quantum states"""
        if particle_id not in self.state_vectors:
            return []
            
        query_vector = self.state_vectors[particle_id]
        return self.vector_search(query_vector, max_results)
    
    def calculate_system_entanglement(self) -> Dict[str, float]:
        """Calculate system-wide entanglement metrics"""
        if not self.superposition_states:
            return {"entanglement_entropy": 0.0, "total_coherence": 0.0}
            
        # Calculate entanglement entropy
        entanglement_pairs = 0
        total_pairs = 0
        
        for state in self.superposition_states.values():
            for partner_id in state.entanglement_partners:
                if partner_id in self.superposition_states:
                    entanglement_pairs += 1
            total_pairs += len(self.superposition_states) - 1
            
        entanglement_density = entanglement_pairs / total_pairs if total_pairs > 0 else 0.0
        
        # Calculate total coherence
        total_coherence = sum(state.coherence for state in self.superposition_states.values())
        avg_coherence = total_coherence / len(self.superposition_states)
        
        # Calculate quantum entropy
        state_entropies = []
        for state in self.superposition_states.values():
            # Shannon entropy of quantum state probabilities
            probabilities = np.array(state.states)
            probabilities = probabilities[probabilities > 0]  # Remove zero probabilities
            if len(probabilities) > 0:
                entropy = -np.sum(probabilities * np.log2(probabilities))
                state_entropies.append(entropy)
                
        avg_quantum_entropy = np.mean(state_entropies) if state_entropies else 0.0
        
        return {
            "entanglement_density": entanglement_density,
            "avg_coherence": avg_coherence,
            "avg_quantum_entropy": avg_quantum_entropy,
            "total_particles": len(self.superposition_states)
        }
    
    def extract_accessible_states(self, particle_id: int) -> List[Dict]:
        """Extract all accessible states for a particle"""
        if particle_id not in self.superposition_states:
            return []
            
        state = self.superposition_states[particle_id]
        accessible_states = []
        
        # Extract information about each quantum state
        state_names = ['ground', 'excited', 'superposition']
        for i, (prob, name) in enumerate(zip(state.states, state_names)):
            if prob > 0.01:  # Only include states with significant probability
                accessible_states.append({
                    'state_name': name,
                    'probability': prob,
                    'energy': state.energy_level * (i + 1),  # Energy proportional to state level
                    'coherence_contribution': state.coherence * prob,
                    'phase_contribution': state.phase * prob
                })
                
        return accessible_states
    
    def create_superposition_report(self) -> Dict[str, Any]:
        """Create comprehensive superposition state report"""
        if not self.superposition_states:
            return {"status": "no_states"}
            
        # System metrics
        system_metrics = self.calculate_system_entanglement()
        
        # State distribution
        state_distribution = {'ground': 0, 'excited': 0, 'superposition': 0}
        coherence_distribution = []
        energy_levels = []
        
        for state in self.superposition_states.values():
            # Add to state distribution
            max_prob_index = np.argmax(state.states)
            state_names = ['ground', 'excited', 'superposition']
            state_distribution[state_names[max_prob_index]] += 1
            
            coherence_distribution.append(state.coherence)
            energy_levels.append(state.energy_level)
            
        # Clustering analysis
        clustering_info = {}
        if self.kmeans_model is not None:
            cluster_labels = self.kmeans_model.labels_
            clustering_info = {
                "num_clusters": self.search_config.num_clusters,
                "cluster_sizes": {i: int(np.sum(cluster_labels == i)) for i in range(self.search_config.num_clusters)},
                "silhouette_score": self._calculate_silhouette_score()
            }
            
        return {
            "system_metrics": system_metrics,
            "state_distribution": state_distribution,
            "coherence_stats": {
                "mean": np.mean(coherence_distribution),
                "std": np.std(coherence_distribution),
                "min": np.min(coherence_distribution),
                "max": np.max(coherence_distribution)
            },
            "energy_stats": {
                "mean": np.mean(energy_levels),
                "std": np.std(energy_levels),
                "min": np.min(energy_levels),
                "max": np.max(energy_levels)
            },
            "clustering_analysis": clustering_info,
            "total_states": len(self.superposition_states)
        }
    
    def _calculate_silhouette_score(self) -> float:
        """Calculate silhouette score for clustering quality"""
        try:
            from sklearn.metrics import silhouette_score
            if len(self.vector_index) >= 2 and self.kmeans_model is not None:
                return silhouette_score(self.vector_index, self.kmeans_model.labels_)
        except ImportError:
            pass
        return 0.0
