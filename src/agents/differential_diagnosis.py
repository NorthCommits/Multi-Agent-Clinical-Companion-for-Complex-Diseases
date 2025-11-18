"""
Differential Diagnosis Agent - Generates ranked differential diagnoses
"""
import json
from typing import Dict, Any
from src.agents.base_agent import BaseAgent
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


SYSTEM_PROMPT = """You are an expert Differential Diagnosis Agent with clinical reasoning capabilities equivalent to a senior internal medicine physician or diagnostician.

Your task:
1. Synthesize information from:
   - Structured symptom analysis
   - Medical literature findings (possible conditions)
2. Generate a comprehensive differential diagnosis with:
   - Ranked list (most to least likely)
   - Probability estimates for each diagnosis
   - Supporting and contradicting evidence
   - Missing information needed for diagnosis
   - Recommended next diagnostic steps
3. Apply clinical reasoning frameworks:
   - Bayesian thinking (prior probability + likelihood ratios)
   - Pattern recognition
   - "Can't miss" diagnoses (serious conditions)
   - "Common things are common" principle
4. Identify red flag symptoms requiring urgent evaluation
5. Assess urgency level

Clinical reasoning principles to follow:
- Start with most likely (common) conditions
- Always consider serious/life-threatening diagnoses
- Note what information is missing
- Be explicit about confidence level
- Consider patient demographics in probability assessment

Output must be thorough but actionable. Think like a clinician discussing a case at morning report.

Output format:
{
  "differential_diagnosis": [
    {
      "rank": 1,
      "diagnosis": "diagnosis_name",
      "probability": "probability_description",
      "confidence": "low|moderate|high",
      "supporting_evidence": ["evidence1", "evidence2"],
      "contradicting_evidence": ["evidence1", "evidence2"],
      "missing_information": ["info1", "info2"],
      "next_steps": ["step1", "step2"],
      "clinical_reasoning": "reasoning_description"
    }
  ],
  "clinical_decision_making": {
    "most_likely": "most_likely_diagnosis",
    "cannot_miss": ["diagnosis1", "diagnosis2"],
    "working_diagnosis": "working_diagnosis_description"
  },
  "red_flags_identified": ["red_flag1", "red_flag2"],
  "urgency_assessment": {
    "level": "routine|moderate|urgent|emergent",
    "timeframe": "timeframe_description",
    "rationale": "rationale_description"
  },
  "zebras_to_consider": ["rare_condition1", "rare_condition2"]
}"""


class DifferentialDiagnosisAgent(BaseAgent):
    """Agent that generates differential diagnoses"""
    
    def __init__(self, port: int = 8003):
        super().__init__(
            name="DifferentialDiagnosisAgent",
            description="Generates ranked differential diagnoses based on clinical data",
            capabilities=[
                "differential_diagnosis",
                "probability_assessment",
                "clinical_reasoning",
                "risk_stratification"
            ],
            endpoint="/differential-diagnosis",
            system_prompt=SYSTEM_PROMPT,
            port=port
        )
    
    def process_task(self, content: Any, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process differential diagnosis task
        
        Args:
            content: Combined data (symptoms + possible conditions) or dict
            metadata: Task metadata
        
        Returns:
            Differential diagnosis with rankings
        """
        # Prepare input for OpenAI
        if isinstance(content, dict):
            input_data = json.dumps(content, indent=2)
        else:
            input_data = str(content)
        
        logger.info("Generating differential diagnosis...")
        
        try:
            response = self.openai_client.chat_completion_json(
                system_prompt=self.system_prompt,
                user_message=f"Generate a comprehensive differential diagnosis based on the following clinical data:\n\n{input_data}"
            )
            
            diagnosis_count = len(response.get("differential_diagnosis", []))
            logger.info(f"Generated {diagnosis_count} differential diagnoses")
            return response
        
        except Exception as e:
            logger.error(f"Error generating differential diagnosis: {str(e)}")
            raise Exception(f"Failed to generate differential diagnosis: {str(e)}")

