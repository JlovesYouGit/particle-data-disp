"""
Data Compressor Module
Implements recursive compression and pathway management for token data
"""

import numpy as np
import zlib
import json
import hashlib
from typing import Dict, List, Tuple, Any, Optional
import pickle
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class CompressionConfig:
    """Configuration for data compression"""
    compression_level: int = 6
    enable_quantization: bool = True
    quantization_bits: int = 8
    enable_polar_conversion: bool = True
    recursive_depth: int = 3

class DataCompressor:
    """Handles data compression using recursive methods and polar quantization"""
    
    def __init__(self, config):
        self.config = config
        self.compression_config = CompressionConfig()
        
    async def compress_state(self, state: Dict) -> bytes:
        """Compress particle system state using recursive compression"""
        # Step 1: Convert to compact format
        compact_data = self._create_compact_representation(state)
        
        # Step 2: Apply polar coordinate conversion if enabled
        if self.compression_config.enable_polar_conversion:
            compact_data = self._apply_polar_conversion(compact_data)
            
        # Step 3: Apply quantization if enabled
        if self.compression_config.enable_quantization:
            compact_data = self._apply_quantization(compact_data)
            
        # Step 4: Recursive compression
        compressed_data = self._recursive_compress(compact_data)
        
        return compressed_data
    
    def _create_compact_representation(self, state: Dict) -> Dict:
        """Create compact representation of particle state"""
        compact = {
            'meta': {
                'step': state['step'],
                'particle_count': len(state['particles'])
            },
            'data': {
                'positions': [],
                'velocities': [],
                'masses': [],
                'radii': [],
                'forces': []
            }
        }
        
        for particle in state['particles']:
            compact['data']['positions'].extend(particle['position'])
            compact['data']['velocities'].extend(particle['velocity'])
            compact['data']['masses'].append(particle['mass'])
            compact['data']['radii'].append(particle['radius'])
            compact['data']['forces'].extend(particle['force'])
            
        return compact
    
    def _apply_polar_conversion(self, data: Dict) -> Dict:
        """Convert Cartesian coordinates to polar for better compression"""
        # Convert positions from Cartesian to polar coordinates
        positions = data['data']['positions']
        polar_positions = []
        
        # Process position triplets (x, y, z)
        for i in range(0, len(positions), 3):
            if i + 2 < len(positions):
                x, y, z = positions[i], positions[i+1], positions[i+2]
                
                # Convert to spherical coordinates
                r = np.sqrt(x**2 + y**2 + z**2)
                if r > 0:
                    theta = np.arctan2(y, x)  # Azimuthal angle
                    phi = np.arccos(z / r) if r > 0 else 0  # Polar angle
                else:
                    theta, phi = 0, 0
                    
                polar_positions.extend([r, theta, phi])
                
        data['data']['positions'] = polar_positions
        
        # Also convert velocities to polar
        velocities = data['data']['velocities']
        polar_velocities = []
        
        for i in range(0, len(velocities), 3):
            if i + 2 < len(velocities):
                vx, vy, vz = velocities[i], velocities[i+1], velocities[i+2]
                
                v_mag = np.sqrt(vx**2 + vy**2 + vz**2)
                if v_mag > 0:
                    v_theta = np.arctan2(vy, vx)
                    v_phi = np.arccos(vz / v_mag) if v_mag > 0 else 0
                else:
                    v_theta, v_phi = 0, 0
                    
                polar_velocities.extend([v_mag, v_theta, v_phi])
                
        data['data']['velocities'] = polar_velocities
        
        return data
    
    def _apply_quantization(self, data: Dict) -> Dict:
        """Apply quantization to reduce data precision"""
        bits = self.compression_config.quantization_bits
        scale = 2**bits
        
        # Quantize continuous values
        for key in ['positions', 'velocities', 'forces']:
            values = data['data'][key]
            quantized = []
            
            for val in values:
                # Quantize to specified bits
                quant_val = int(val * scale) / scale
                quantized.append(quant_val)
                
            data['data'][key] = quantized
            
        # Quantize masses and radii
        for key in ['masses', 'radii']:
            values = data['data'][key]
            quantized = []
            
            for val in values:
                quant_val = int(val * scale) / scale
                quantized.append(quant_val)
                
            data['data'][key] = quantized
            
        return data
    
    def _recursive_compress(self, data: Any, depth: int = 0) -> bytes:
        """Apply recursive compression with multiple levels"""
        if depth >= self.compression_config.recursive_depth:
            return self._final_compress(data)
            
        # Convert to JSON string
        json_str = json.dumps(data, separators=(',', ':'))
        
        # Apply compression
        compressed = zlib.compress(
            json_str.encode('utf-8'),
            level=self.compression_config.compression_level
        )
        
        # If compression ratio is good, return; otherwise try recursive approach
        compression_ratio = len(compressed) / len(json_str.encode('utf-8'))
        
        if compression_ratio < 0.5 or depth >= 2:
            return compressed
        else:
            # Try recursive compression on smaller chunks
            return self._chunked_recursive_compress(data, depth + 1)
    
    def _chunked_recursive_compress(self, data: Dict, depth: int) -> bytes:
        """Compress data by chunking and recursive compression"""
        chunks = []
        
        # Split data into chunks
        if 'data' in data:
            for key, values in data['data'].items():
                chunk_data = {key: values}
                compressed_chunk = self._recursive_compress(chunk_data, depth)
                chunks.append(compressed_chunk)
                
        # Compress metadata separately
        meta_data = {k: v for k, v in data.items() if k != 'data'}
        compressed_meta = self._recursive_compress(meta_data, depth)
        
        # Combine all chunks
        combined = b''.join([compressed_meta] + chunks)
        
        # Final compression
        return zlib.compress(combined, level=self.compression_config.compression_level)
    
    def _final_compress(self, data: Any) -> bytes:
        """Final compression step"""
        if isinstance(data, (dict, list)):
            json_str = json.dumps(data, separators=(',', ':'))
            return zlib.compress(json_str.encode('utf-8'))
        elif isinstance(data, str):
            return zlib.compress(data.encode('utf-8'))
        else:
            return zlib.compress(pickle.dumps(data))
    
    async def decompress_state(self, compressed_data: bytes) -> Dict:
        """Decompress compressed state data"""
        try:
            # First decompression
            decompressed = zlib.decompress(compressed_data)
            
            # Try to decode as JSON first
            try:
                json_str = decompressed.decode('utf-8')
                data = json.loads(json_str)
            except:
                # If not JSON, try pickle
                data = pickle.loads(decompressed)
                
            # Reverse polar conversion if it was applied
            if isinstance(data, dict) and 'data' in data:
                # Check if data looks like polar coordinates
                positions = data['data'].get('positions', [])
                if len(positions) > 0 and isinstance(positions[0], float):
                    # Likely polar coordinates, convert back
                    data = self._reverse_polar_conversion(data)
                    
            return data
            
        except Exception as e:
            logger.error(f"Decompression failed: {e}")
            return {}
    
    def _reverse_polar_conversion(self, data: Dict) -> Dict:
        """Convert polar coordinates back to Cartesian"""
        # Convert positions from polar to Cartesian
        positions = data['data']['positions']
        cartesian_positions = []
        
        for i in range(0, len(positions), 3):
            if i + 2 < len(positions):
                r, theta, phi = positions[i], positions[i+1], positions[i+2]
                
                # Convert to Cartesian
                x = r * np.sin(phi) * np.cos(theta)
                y = r * np.sin(phi) * np.sin(theta)
                z = r * np.cos(phi)
                
                cartesian_positions.extend([x, y, z])
                
        data['data']['positions'] = cartesian_positions
        
        # Convert velocities from polar to Cartesian
        velocities = data['data']['velocities']
        cartesian_velocities = []
        
        for i in range(0, len(velocities), 3):
            if i + 2 < len(velocities):
                v_mag, v_theta, v_phi = velocities[i], velocities[i+1], velocities[i+2]
                
                # Convert to Cartesian
                vx = v_mag * np.sin(v_phi) * np.cos(v_theta)
                vy = v_mag * np.sin(v_phi) * np.sin(v_theta)
                vz = v_mag * np.cos(v_phi)
                
                cartesian_velocities.extend([vx, vy, vz])
                
        data['data']['velocities'] = cartesian_velocities
        
        return data
    
    def calculate_compression_ratio(self, original_data: Dict, compressed_data: bytes) -> float:
        """Calculate compression ratio"""
        original_size = len(json.dumps(original_data).encode('utf-8'))
        compressed_size = len(compressed_data)
        
        return compressed_size / original_size
    
    def extract_data_features(self, data: Dict) -> Dict[str, Any]:
        """Extract features from compressed data for AI processing"""
        features = {}
        
        if 'data' in data:
            # Statistical features
            positions = data['data']['positions']
            velocities = data['data']['velocities']
            masses = data['data']['masses']
            
            # Position statistics
            if positions:
                pos_array = np.array(positions)
                features['position_mean'] = np.mean(pos_array)
                features['position_std'] = np.std(pos_array)
                features['position_min'] = np.min(pos_array)
                features['position_max'] = np.max(pos_array)
                
            # Velocity statistics
            if velocities:
                vel_array = np.array(velocities)
                features['velocity_mean'] = np.mean(vel_array)
                features['velocity_std'] = np.std(vel_array)
                features['velocity_rms'] = np.sqrt(np.mean(vel_array**2))
                
            # Mass statistics
            if masses:
                mass_array = np.array(masses)
                features['mass_mean'] = np.mean(mass_array)
                features['mass_total'] = np.sum(mass_array)
                
        return features
