"""
AI Integration Module
Manages AI system integration with seed management and API connections
"""

import asyncio
import aiohttp
import json
import hashlib
import numpy as np
from typing import Dict, List, Optional, Any
import logging
from dataclasses import dataclass
import time

logger = logging.getLogger(__name__)

@dataclass
class AIConfig:
    """Configuration for AI integration"""
    api_endpoint: str = "https://api.example.com/v1/generate"
    api_key: Optional[str] = None
    model_name: str = "gemini-2.0-flash"
    default_seed: int = 42
    max_tokens: int = 2048
    temperature: float = 0.7
    timeout: int = 30

class AIIntegration:
    """Handles integration with AI systems for particle simulation feedback"""
    
    def __init__(self, config):
        self.config = config
        self.ai_config = AIConfig()
        self.session: Optional[aiohttp.ClientSession] = None
        self.seed_history: List[int] = []
        self.response_cache: Dict[str, Dict] = {}
        
    async def initialize(self):
        """Initialize AI integration components"""
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=self.ai_config.timeout)
        )
        logger.info("AI integration initialized")
        
    async def close(self):
        """Close AI integration resources"""
        if self.session:
            await self.session.close()
            
    async def process_state(self, compressed_data: bytes, state_hash: str, superpositions: List[Dict]) -> Dict:
        """Process particle state through AI system"""
        try:
            # Generate seed from state hash
            seed = self._generate_seed_from_hash(state_hash)
            
            # Prepare input data for AI
            ai_input = self._prepare_ai_input(compressed_data, superpositions, seed)
            
            # Check cache first
            cache_key = f"{state_hash}_{seed}"
            if cache_key in self.response_cache:
                logger.info("Using cached AI response")
                return self.response_cache[cache_key]
                
            # Process through AI
            ai_response = await self._call_ai_api(ai_input, seed)
            
            # Cache response
            self.response_cache[cache_key] = ai_response
            
            # Update seed history
            self.seed_history.append(seed)
            if len(self.seed_history) > 1000:  # Limit history size
                self.seed_history = self.seed_history[-500:]
                
            return ai_response
            
        except Exception as e:
            logger.error(f"AI processing failed: {e}")
            return self._generate_fallback_response(state_hash)
    
    def _generate_seed_from_hash(self, state_hash: str) -> int:
        """Generate deterministic seed from state hash"""
        # Convert hash to integer seed
        hash_int = int(state_hash, 16) if state_hash.startswith('0x') else int(hash_hash(state_hash), 16)
        seed = hash_int % (2**32)  # Ensure 32-bit seed
        
        # Apply golden ratio for better distribution
        golden_ratio = 1.618033988749895
        seed = int(seed * golden_ratio) % (2**32)
        
        return seed
    
    def _prepare_ai_input(self, compressed_data: bytes, superpositions: List[Dict], seed: int) -> Dict:
        """Prepare input data for AI processing"""
        # Extract features from compressed data
        data_size = len(compressed_data)
        data_hash = hashlib.sha256(compressed_data).hexdigest()[:16]
        
        # Prepare superposition data
        superposition_summary = self._summarize_superpositions(superpositions)
        
        # Create AI prompt
        prompt = f"""
        Analyze particle simulation state and provide trajectory optimization guidance.
        
        State Information:
        - Data Size: {data_size} bytes
        - Data Hash: {data_hash}
        - Seed: {seed}
        - Superpositions: {len(superpositions)}
        - Superposition Summary: {superposition_summary}
        
        Provide feedback in JSON format with:
        - trajectory_adjustments: Array of particle_id and velocity_delta
        - optimization_suggestions: General recommendations
        - collision_predictions: Predicted collision points
        - entropy_metrics: Entropy and diversity measures
        """
        
        return {
            "prompt": prompt.strip(),
            "seed": seed,
            "max_tokens": self.ai_config.max_tokens,
            "temperature": self.ai_config.temperature,
            "model": self.ai_config.model_name
        }
    
    def _summarize_superpositions(self, superpositions: List[Dict]) -> Dict:
        """Summarize superposition data for AI input"""
        if not superpositions:
            return {"count": 0, "states": []}
            
        summary = {
            "count": len(superpositions),
            "avg_coherence": 0,
            "dominant_states": [],
            "energy_distribution": {}
        }
        
        # Calculate average coherence
        coherences = [s.get('coherence', 0) for s in superpositions]
        summary['avg_coherence'] = np.mean(coherences) if coherences else 0
        
        # Find dominant states
        state_counts = {}
        for s in superpositions:
            state = s.get('state', 'unknown')
            state_counts[state] = state_counts.get(state, 0) + 1
            
        # Sort by frequency and take top 5
        sorted_states = sorted(state_counts.items(), key=lambda x: x[1], reverse=True)
        summary['dominant_states'] = sorted_states[:5]
        
        return summary
    
    async def _call_ai_api(self, ai_input: Dict, seed: int) -> Dict:
        """Call AI API with prepared input"""
        try:
            if not self.session:
                raise ValueError("AI session not initialized")
                
            # Prepare API request
            request_data = {
                "model": ai_input["model"],
                "prompt": ai_input["prompt"],
                "max_tokens": ai_input["max_tokens"],
                "temperature": ai_input["temperature"],
                "seed": seed,
                "generation_config": {
                    "seed": seed
                }
            }
            
            # Make API call
            async with self.session.post(
                self.ai_config.api_endpoint,
                json=request_data,
                headers={"Authorization": f"Bearer {self.ai_config.api_key}"} if self.ai_config.api_key else {}
            ) as response:
                if response.status == 200:
                    result = await response.json()
                    return self._parse_ai_response(result)
                else:
                    logger.error(f"AI API error: {response.status}")
                    return self._generate_fallback_response(f"api_error_{response.status}")
                    
        except Exception as e:
            logger.error(f"AI API call failed: {e}")
            return self._generate_fallback_response(str(e))
    
    def _parse_ai_response(self, ai_result: Dict) -> Dict:
        """Parse AI response into structured format"""
        try:
            # Extract response text
            response_text = ai_result.get('response', '') or ai_result.get('text', '') or ai_result.get('content', '')
            
            # Try to parse JSON from response
            try:
                parsed_response = json.loads(response_text)
            except:
                # If not JSON, create structured response from text
                parsed_response = {
                    "trajectory_adjustments": [],
                    "optimization_suggestions": response_text[:200],
                    "collision_predictions": [],
                    "entropy_metrics": {"entropy": 0.5, "diversity": 0.5}
                }
                
            # Validate and sanitize response
            validated_response = {
                "trajectory_adjustments": parsed_response.get("trajectory_adjustments", []),
                "optimization_suggestions": parsed_response.get("optimization_suggestions", ""),
                "collision_predictions": parsed_response.get("collision_predictions", []),
                "entropy_metrics": parsed_response.get("entropy_metrics", {}),
                "raw_response": response_text[:500]  # Truncate for storage
            }
            
            return validated_response
            
        except Exception as e:
            logger.error(f"Failed to parse AI response: {e}")
            return self._generate_fallback_response("parse_error")
    
    def _generate_fallback_response(self, error_code: str) -> Dict:
        """Generate fallback response when AI processing fails"""
        return {
            "trajectory_adjustments": [],
            "optimization_suggestions": f"Using fallback optimization due to {error_code}",
            "collision_predictions": [],
            "entropy_metrics": {"entropy": 0.3, "diversity": 0.3},
            "error": error_code
        }
    
    async def batch_process_states(self, states_batch: List[Tuple[bytes, str, List[Dict]]]) -> List[Dict]:
        """Process multiple states in parallel"""
        tasks = []
        for compressed_data, state_hash, superpositions in states_batch:
            task = self.process_state(compressed_data, state_hash, superpositions)
            tasks.append(task)
            
        # Execute all tasks in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Handle exceptions and return valid results
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"Batch processing error for item {i}: {result}")
                processed_results.append(self._generate_fallback_response(f"batch_error_{i}"))
            else:
                processed_results.append(result)
                
        return processed_results
    
    def calculate_seed_statistics(self) -> Dict:
        """Calculate statistics about seed usage"""
        if not self.seed_history:
            return {"count": 0, "entropy": 0}
            
        seeds = np.array(self.seed_history)
        
        # Calculate seed entropy
        unique_seeds, counts = np.unique(seeds, return_counts=True)
        probabilities = counts / len(seeds)
        entropy = -np.sum(probabilities * np.log2(probabilities))
        
        return {
            "count": len(seeds),
            "unique_count": len(unique_seeds),
            "entropy": entropy,
            "diversity": len(unique_seeds) / len(seeds),
            "recent_seeds": seeds[-10:].tolist() if len(seeds) >= 10 else seeds.tolist()
        }
    
    def optimize_seed_sequence(self, target_entropy: float = 0.8) -> List[int]:
        """Generate optimized seed sequence for maximum entropy"""
        if target_entropy <= 0 or target_entropy >= 1:
            target_entropy = 0.8
            
        # Generate seeds using different strategies
        seeds = []
        
        # Strategy 1: Sequential with golden ratio
        base_seed = self.ai_config.default_seed
        golden_ratio = 1.618033988749895
        
        for i in range(100):
            seed = int((base_seed + i * golden_ratio * 1000)) % (2**32)
            seeds.append(seed)
            
        # Strategy 2: Hash-based
        for i in range(100):
            input_str = f"particle_simulation_{i}_{time.time()}"
            seed = int(hashlib.sha256(input_str.encode()).hexdigest(), 16) % (2**32)
            seeds.append(seed)
            
        # Calculate entropy and select best subset
        unique_seeds, counts = np.unique(seeds, return_counts=True)
        current_entropy = -np.sum((counts/len(seeds)) * np.log2(counts/len(seeds)))
        
        if current_entropy >= target_entropy:
            return seeds[:100]  # Return first 100 if entropy is good
        else:
            # Return all seeds for maximum diversity
            return seeds.tolist()
