"""
Hash Manager Module
Implements parallel hash matching and data relocation algorithms
"""

import numpy as np
import hashlib
import mmh3  # MurmurHash3 for fast hashing
from typing import Dict, List, Tuple, Optional, Any
import logging
from dataclasses import dataclass
import json
from concurrent.futures import ThreadPoolExecutor
import threading

logger = logging.getLogger(__name__)

@dataclass
class HashConfig:
    """Configuration for hash management"""
    hash_algorithm: str = "sha256"
    enable_parallel: bool = True
    max_threads: int = 8
    table_size: int = 1000000  # 10^6 grid size
    probe_limit: int = 10

class HashManager:
    """Manages parallel hash matching and data relocation for particle simulation"""
    
    def __init__(self, config):
        self.config = config
        self.hash_config = HashConfig()
        self.hash_table: Dict[str, Any] = {}
        self.parallel_lock = threading.Lock()
        self.thread_pool = ThreadPoolExecutor(max_workers=self.hash_config.max_threads)
        
    def generate_hash(self, data: bytes) -> str:
        """Generate hash for compressed data"""
        if self.hash_config.hash_algorithm == "sha256":
            return hashlib.sha256(data).hexdigest()
        elif self.hash_config.hash_algorithm == "murmur":
            # Use MurmurHash3 for faster hashing
            hash_int = mmh3.hash128(data)
            return hex(hash_int)[2:]  # Remove '0x' prefix
        else:
            # Fallback to SHA256
            return hashlib.sha256(data).hexdigest()
    
    def parallel_hash_match(self, particles: List) -> Dict[int, str]:
        """Generate parallel hashes for all particles"""
        if not self.hash_config.enable_parallel:
            return self._sequential_hash_match(particles)
            
        # Split particles into chunks for parallel processing
        chunk_size = max(1, len(particles) // self.hash_config.max_threads)
        particle_chunks = [particles[i:i+chunk_size] for i in range(0, len(particles), chunk_size)]
        
        # Process chunks in parallel
        futures = []
        for chunk in particle_chunks:
            future = self.thread_pool.submit(self._process_particle_chunk, chunk)
            futures.append(future)
            
        # Collect results
        particle_hashes = {}
        for future in futures:
            chunk_hashes = future.result()
            particle_hashes.update(chunk_hashes)
            
        return particle_hashes
    
    def _process_particle_chunk(self, particles: List) -> Dict[int, str]:
        """Process a chunk of particles to generate hashes"""
        chunk_hashes = {}
        
        for particle in particles:
            # Create particle signature
            signature = self._create_particle_signature(particle)
            particle_hash = self.generate_hash(signature.encode())
            chunk_hashes[particle.id] = particle_hash
            
        return chunk_hashes
    
    def _create_particle_signature(self, particle) -> str:
        """Create unique signature for particle"""
        signature_data = {
            'id': particle.id,
            'mass': particle.mass,
            'position': particle.position.tolist(),
            'velocity': particle.velocity.tolist(),
            'radius': particle.radius
        }
        return json.dumps(signature_data, sort_keys=True, separators=(',', ':'))
    
    def _sequential_hash_match(self, particles: List) -> Dict[int, str]:
        """Sequential hash matching for fallback"""
        particle_hashes = {}
        
        for particle in particles:
            signature = self._create_particle_signature(particle)
            particle_hash = self.generate_hash(signature.encode())
            particle_hashes[particle.id] = particle_hash
            
        return particle_hashes
    
    def relocate_data_via_hash(self, particle_hashes: Dict[int, str]) -> Dict[str, List[int]]:
        """Relocate data using hash-based nearest match trading"""
        # Create hash buckets for LSH (Locality Sensitive Hashing)
        buckets = self._create_hash_buckets(particle_hashes)
        
        # Perform nearest match trading
        relocation_map = {}
        for bucket_id, particle_ids in buckets.items():
            if len(particle_ids) > 1:
                # Find nearest matches within bucket
                matches = self._find_nearest_matches(particle_ids, particle_hashes)
                for pid, nearest in matches.items():
                    if pid not in relocation_map:
                        relocation_map[pid] = []
                    relocation_map[pid].extend(nearest)
                    
        return relocation_map
    
    def _create_hash_buckets(self, particle_hashes: Dict[int, str]) -> Dict[str, List[int]]:
        """Create hash buckets using LSH"""
        buckets = {}
        
        for particle_id, hash_str in particle_hashes.items():
            # Use first 8 characters for bucket assignment (simplified LSH)
            bucket_id = hash_str[:8]
            
            if bucket_id not in buckets:
                buckets[bucket_id] = []
            buckets[bucket_id].append(particle_id)
            
        return buckets
    
    def _find_nearest_matches(self, particle_ids: List[int], particle_hashes: Dict[int, str]) -> Dict[int, List[int]]:
        """Find nearest matches using hash similarity"""
        matches = {}
        
        for i, pid1 in enumerate(particle_ids):
            nearest_matches = []
            hash1 = particle_hashes[pid1]
            
            for j, pid2 in enumerate(particle_ids):
                if i != j:
                    hash2 = particle_hashes[pid2]
                    similarity = self._calculate_hash_similarity(hash1, hash2)
                    
                    if similarity > 0.8:  # High similarity threshold
                        nearest_matches.append(pid2)
                        
            matches[pid1] = nearest_matches
            
        return matches
    
    def _calculate_hash_similarity(self, hash1: str, hash2: str) -> float:
        """Calculate similarity between two hashes"""
        if len(hash1) != len(hash2):
            return 0.0
            
        # Count matching characters
        matches = sum(c1 == c2 for c1, c2 in zip(hash1, hash2))
        similarity = matches / len(hash1)
        
        return similarity
    
    def parallel_probing_sequence(self, key: str, thread_rank: int = 0) -> List[int]:
        """Generate parallel probing sequence for hash table access"""
        base_hash = int(hash(key), 16) if key.startswith('0x') else int(hashlib.sha256(key.encode()).hexdigest(), 16)
        
        # Generate probing sequence: i = (hash(k) + probe_step * t) mod capacity
        probe_sequence = []
        capacity = self.hash_config.table_size
        
        for t in range(self.hash_config.probe_limit):
            # Linear probing with thread offset
            probe_index = (base_hash + t * thread_rank + t * t) % capacity
            probe_sequence.append(probe_index)
            
        return probe_sequence
    
    def hash_warp_paths(self, trajectories: Dict[int, List]) -> Dict[int, str]:
        """Hash warped particle trajectories for path tracing"""
        warped_hashes = {}
        
        for particle_id, trajectory in trajectories.items():
            if len(trajectory) > 1:
                # Create warped path signature
                warped_signature = self._create_warp_signature(trajectory)
                warped_hash = self.generate_hash(warped_signature.encode())
                warped_hashes[particle_id] = warped_hash
                
        return warped_hashes
    
    def _create_warp_signature(self, trajectory: List) -> str:
        """Create signature for warped trajectory"""
        # Extract key features from trajectory
        positions = np.array(trajectory)
        
        # Calculate trajectory features
        if len(positions) > 1:
            # Path length
            displacements = np.diff(positions, axis=0)
            path_length = np.sum(np.linalg.norm(displacements, axis=1))
            
            # Curvature estimation
            if len(positions) > 2:
                curvatures = []
                for i in range(1, len(positions) - 1):
                    v1 = positions[i] - positions[i-1]
                    v2 = positions[i+1] - positions[i]
                    
                    if np.linalg.norm(v1) > 0 and np.linalg.norm(v2) > 0:
                        cos_angle = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
                        curvature = np.arccos(np.clip(cos_angle, -1, 1))
                        curvatures.append(curvature)
                        
                avg_curvature = np.mean(curvatures) if curvatures else 0
            else:
                avg_curvature = 0
                
            # Start and end positions
            start_pos = positions[0].tolist()
            end_pos = positions[-1].tolist()
            
            # Create signature
            signature = {
                'path_length': float(path_length),
                'avg_curvature': float(avg_curvature),
                'start_pos': start_pos,
                'end_pos': end_pos,
                'num_points': len(positions)
            }
        else:
            signature = {'single_point': positions[0].tolist() if len(positions) > 0 else []}
            
        return json.dumps(signature, sort_keys=True, separators=(',', ':'))
    
    def optimize_hash_distribution(self, hashes: List[str]) -> Dict[str, Any]:
        """Optimize hash distribution for parallel processing"""
        if not hashes:
            return {"entropy": 0, "distribution": {}}
            
        # Calculate hash distribution
        hash_prefixes = [h[:4] for h in hashes]  # Use first 4 chars
        prefix_counts = {}
        
        for prefix in hash_prefixes:
            prefix_counts[prefix] = prefix_counts.get(prefix, 0) + 1
            
        # Calculate entropy
        total_hashes = len(hashes)
        probabilities = np.array(list(prefix_counts.values())) / total_hashes
        entropy = -np.sum(probabilities * np.log2(probabilities))
        
        # Find optimal distribution strategy
        optimal_strategy = self._determine_optimal_strategy(prefix_counts)
        
        return {
            "entropy": entropy,
            "distribution": prefix_counts,
            "optimal_strategy": optimal_strategy,
            "collision_rate": 1 - len(set(hashes)) / total_hashes
        }
    
    def _determine_optimal_strategy(self, prefix_counts: Dict[str, int]) -> str:
        """Determine optimal hash distribution strategy"""
        if not prefix_counts:
            return "uniform"
            
        counts = list(prefix_counts.values())
        max_count = max(counts)
        min_count = min(counts)
        
        if max_count - min_count <= 2:
            return "uniform"
        elif max_count > min_count * 3:
            return "skewed"
        else:
            return "moderate"
    
    def create_void_contained_space(self, data_size: int) -> Dict[str, Any]:
        """Create void-contained space for parallel hash processing"""
        # Calculate optimal table size based on data size
        table_size = max(self.hash_config.table_size, data_size * 2)
        
        # Create void space structure
        void_space = {
            "capacity": table_size,
            "occupied_slots": 0,
            "load_factor": 0.0,
            "collision_zones": [],
            "parallel_regions": []
        }
        
        # Divide space into parallel regions
        num_regions = self.hash_config.max_threads
        region_size = table_size // num_regions
        
        for i in range(num_regions):
            region = {
                "id": i,
                "start": i * region_size,
                "end": (i + 1) * region_size if i < num_regions - 1 else table_size,
                "thread_id": i
            }
            void_space["parallel_regions"].append(region)
            
        return void_space
    
    def cleanup(self):
        """Cleanup resources"""
        if self.thread_pool:
            self.thread_pool.shutdown(wait=True)
