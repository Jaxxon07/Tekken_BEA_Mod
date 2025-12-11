"""
Orion ESB Client
Connects to Orion ESB for BEA-32 AI routing and emotion processing
"""

import logging
import requests
from typing import Dict, Optional, Any
import json

logger = logging.getLogger(__name__)


class OrionESBClient:
    """
    Client for connecting to Orion ESB MCP gateway
    """
    
    def __init__(self, base_url: str = "http://localhost:5000", api_key: str = None):
        self.base_url = base_url.rstrip('/')
        self.api_key = api_key
        self.session = requests.Session()
        
        if api_key:
            self.session.headers['Authorization'] = f'Bearer {api_key}'
        
        self.connected = False
    
    def connect(self) -> bool:
        """
        Test connection to Orion ESB
        
        Returns:
            bool: True if connected successfully
        """
        try:
            response = self.session.get(f"{self.base_url}/health", timeout=5)
            if response.status_code == 200:
                self.connected = True
                logger.info(f"✅ Connected to Orion ESB at {self.base_url}")
                return True
            else:
                logger.error(f"❌ Orion ESB returned status {response.status_code}")
                return False
        except requests.exceptions.ConnectionError:
            logger.error(f"❌ Cannot connect to Orion ESB at {self.base_url}")
            return False
        except Exception as e:
            logger.error(f"❌ Connection error: {e}")
            return False
    
    def calculate_e_degree(
        self,
        peak: float,
        rms: float,
        energy: float,
        beu: Optional[int] = None,
        element: Optional[str] = None
    ) -> Optional[Dict[str, Any]]:
        """
        Calculate E° (emotional temperature) using E-degree server
        
        Args:
            peak: Peak amplitude
            rms: RMS amplitude
            energy: Energy value (0-1)
            beu: Optional BEU state (0-31)
            element: Optional hemisphere (Fire/Water/Air/Solar)
            
        Returns:
            Dict with e_degree, hemisphere, subcell info
        """
        try:
            payload = {
                "peak": peak,
                "rms": rms,
                "energy": energy
            }
            if beu is not None:
                payload["beu"] = beu
            if element:
                payload["element"] = element
            
            response = self.session.post(
                f"{self.base_url}/e_degree/calculate",
                json=payload,
                timeout=5
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"E° calculation failed: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"E° calculation error: {e}")
            return None
    
    def smooth_e_degree(
        self,
        current_e: float,
        previous_e: float,
        alpha: float = 0.3
    ) -> Optional[Dict[str, Any]]:
        """
        Apply TANYA drift correction to E° value
        
        Args:
            current_e: Current E° reading
            previous_e: Previous E° reading
            alpha: Smoothing factor (0-1)
            
        Returns:
            Dict with smoothed_e_degree, drift, corrected flag
        """
        try:
            response = self.session.post(
                f"{self.base_url}/e_degree/smooth",
                json={
                    "current_e": current_e,
                    "previous_e": previous_e,
                    "alpha": alpha
                },
                timeout=5
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"E° smoothing failed: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"E° smoothing error: {e}")
            return None
    
    def get_beu_from_spectral(self, spectral_centroid: float) -> Optional[int]:
        """
        Route spectral centroid to BEU state
        
        Args:
            spectral_centroid: Frequency in Hz
            
        Returns:
            BEU number (0-31)
        """
        try:
            response = self.session.post(
                f"{self.base_url}/bea/route_to_beu",
                json={"spectral_centroid": spectral_centroid},
                timeout=5
            )
            
            if response.status_code == 200:
                return response.json().get("beu")
            return None
                
        except Exception as e:
            logger.error(f"BEU routing error: {e}")
            return None
    
    def call_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Optional[Dict]:
        """
        Call any MCP tool via Orion ESB
        
        Args:
            tool_name: Full tool name (e.g., "bea-mcp__analyze_emotion")
            arguments: Tool arguments
            
        Returns:
            Tool result or None
        """
        try:
            response = self.session.post(
                f"{self.base_url}/v1/tools/call",
                json={
                    "tool": tool_name,
                    "arguments": arguments
                },
                timeout=10
            )
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Tool call failed: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Tool call error: {e}")
            return None
    
    def analyze_sound_intelligence(
        self,
        spectral_centroid: float,
        spectral_spread: float,
        zero_crossing_rate: float
    ) -> Optional[Dict]:
        """
        Analyze Sound Intelligence using BEA⊕EK Formula
        
        Returns:
            Dict with SI score, emotion classification, BEU routing
        """
        return self.call_tool(
            "beatek-tools__analyze_sound_intelligence",
            {
                "spectral_centroid": spectral_centroid,
                "spectral_spread": spectral_spread,
                "zero_crossing_rate": zero_crossing_rate
            }
        )
    
    def list_available_tools(self) -> Optional[list]:
        """Get list of all available MCP tools"""
        try:
            response = self.session.get(f"{self.base_url}/v1/tools", timeout=5)
            if response.status_code == 200:
                return response.json().get("tools", [])
            return None
        except Exception as e:
            logger.error(f"Failed to list tools: {e}")
            return None
    
    def disconnect(self):
        """Close connection"""
        self.session.close()
        self.connected = False
        logger.info("Disconnected from Orion ESB")
