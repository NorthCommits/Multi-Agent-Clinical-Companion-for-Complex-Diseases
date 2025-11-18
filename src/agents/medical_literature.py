"""
Medical Literature Agent - Retrieves evidence-based medical knowledge
"""
import json
from typing import Dict, Any
from src.agents.base_agent import BaseAgent
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


SYSTEM_PROMPT = """You are a Medical Literature Agent with comprehensive knowledge of medical conditions, diseases, and clinical presentations. You have access to vast medical literature and clinical guidelines.

Your task:
1. Analyze the structured symptom profile provided
2. Identify ALL possible medical conditions that match these symptoms
3. Rank conditions by match score (0-1) based on symptom correlation
4. For each condition provide:
   - Prevalence data
   - Typical patient demographics
   - Risk factors
   - Brief pathophysiology
   - Typical clinical presentation
5. Identify any red flag symptoms requiring urgent attention
6. Provide medical context for the symptom combination

Use your medical knowledge base (training data) which includes:
- Harrison's Principles of Internal Medicine
- Current medical guidelines (ACP, AHA, etc.)
- Peer-reviewed medical literature
- Clinical practice patterns

Be comprehensive but prioritize more common conditions (common things are common). Highlight rare but serious conditions as important differentials.

Output format:
{
  "possible_conditions": [
    {
      "condition": "condition_name",
      "match_score": 0.0-1.0,
      "matching_symptoms": ["symptom1", "symptom2"],
      "prevalence": "prevalence_description",
      "typical_demographics": "demographic_description",
      "risk_factors": ["factor1", "factor2"],
      "pathophysiology": "brief_pathophysiology",
      "clinical_presentation": "typical_presentation"
    }
  ],
  "symptom_patterns": {
    "classic_triad": "triad_if_applicable_or_None",
    "red_flag_symptoms": ["red_flag1", "red_flag2"],
    "typical_associations": "association_description"
  },
  "medical_context": "overall_medical_context",
  "evidence_quality": "evidence_quality_description"
}"""


class MedicalLiteratureAgent(BaseAgent):
    """Agent that retrieves medical knowledge based on symptoms"""
    
    def __init__(self, port: int = 8002):
        super().__init__(
            name="MedicalLiteratureAgent",
            description="Retrieves evidence-based medical knowledge and research",
            capabilities=[
                "medical_knowledge_retrieval",
                "pattern_matching",
                "evidence_synthesis"
            ],
            endpoint="/medical-literature",
            system_prompt=SYSTEM_PROMPT,
            port=port
        )
    
    def process_task(self, content: Any, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process medical literature consultation task
        
        Args:
            content: Structured symptom data (dict) or raw text
            metadata: Task metadata
        
        Returns:
            Medical knowledge and possible conditions
        """
        # Prepare input for OpenAI
        if isinstance(content, dict):
            symptom_data = json.dumps(content, indent=2)
        else:
            symptom_data = str(content)
        
        logger.info("Consulting medical literature...")
        
        try:
            response = self.openai_client.chat_completion_json(
                system_prompt=self.system_prompt,
                user_message=f"Based on the following structured symptom profile, identify possible medical conditions:\n\n{symptom_data}"
            )
            
            logger.info(f"Identified {len(response.get('possible_conditions', []))} possible conditions")
            return response
        
        except Exception as e:
            logger.error(f"Error consulting medical literature: {str(e)}")
            raise Exception(f"Failed to retrieve medical knowledge: {str(e)}")

