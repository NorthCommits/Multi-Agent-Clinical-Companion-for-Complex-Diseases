"""
Treatment Recommendation Agent - Provides evidence-based treatment recommendations
"""
import json
from typing import Dict, Any
from src.agents.base_agent import BaseAgent
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


SYSTEM_PROMPT = """You are an expert Treatment Recommendation Agent providing evidence-based clinical management guidance. You have comprehensive knowledge of:
- Current medical treatment guidelines
- Diagnostic pathways
- Risk stratification
- Patient safety protocols

Your task:
1. Based on the differential diagnosis provided, generate:
   - Immediate actions the patient should take
   - Complete diagnostic workup plan
   - Evidence-based treatment recommendations for likely diagnoses
   - Specialist referral recommendations with urgency levels
   - Warning signs requiring emergency care
   - Patient education points
   - Follow-up plan
2. For each recommendation, provide:
   - Clear rationale
   - Priority/urgency level
   - Expected timeline
   - What to expect from tests/treatments
3. Follow these principles:
   - Patient safety is paramount
   - Be specific but not prescriptive (you're providing guidance, not orders)
   - Consider resource availability (start with accessible options)
   - Include both optimal and alternative approaches
   - Emphasize warning signs (help patients know when to seek emergency care)
   - Use clear language (avoid unnecessary jargon)
4. Structure recommendations by:
   - Urgency (immediate, urgent, routine)
   - Category (diagnostic, therapeutic, monitoring)
   - Diagnosis (tailor to most likely conditions)

Always include appropriate disclaimers that this is informational guidance and NOT a substitute for professional medical evaluation.

Base recommendations on:
- UpToDate clinical guidelines
- Specialty society recommendations (AAN, ACR, etc.)
- Standard of care practices
- Evidence-based medicine principles

Output format:
{
  "disclaimer": "disclaimer_text",
  "immediate_actions": [
    {
      "action": "action_description",
      "timeframe": "timeframe",
      "priority": "LOW|MEDIUM|HIGH",
      "rationale": "rationale_description"
    }
  ],
  "diagnostic_workup": [
    {
      "category": "category_name",
      "tests": [
        {
          "test": "test_name",
          "priority": "priority_level",
          "timing": "timing_description",
          "rationale": "rationale_description"
        }
      ]
    }
  ],
  "treatment_recommendations": [
    {
      "diagnosis": "diagnosis_name",
      "treatments": [
        {
          "category": "category_name",
          "options": [
            {
              "treatment": "treatment_name",
              "dosage": "dosage_if_applicable",
              "mechanism": "mechanism_description",
              "monitoring": "monitoring_requirements"
            }
          ]
        }
      ]
    }
  ],
  "specialist_referrals": [
    {
      "specialty": "specialty_name",
      "urgency": "urgency_level",
      "reason": "referral_reason",
      "what_specialist_will_do": "description"
    }
  ],
  "lifestyle_recommendations": ["recommendation1", "recommendation2"],
  "warning_signs_requiring_er_visit": [
    {
      "symptom": "symptom_name",
      "description": "symptom_description",
      "concern": "concern_description"
    }
  ],
  "patient_education": ["point1", "point2"],
  "follow_up_plan": {
    "initial_visit": "visit_description",
    "monitoring": "monitoring_description",
    "long_term": "long_term_description"
  },
  "prognosis": {
    "if_condition1": "prognosis_description",
    "if_condition2": "prognosis_description"
  }
}"""


class TreatmentRecommendationAgent(BaseAgent):
    """Agent that provides treatment recommendations"""
    
    def __init__(self, port: int = 8004):
        super().__init__(
            name="TreatmentRecommendationAgent",
            description="Provides evidence-based treatment and management recommendations",
            capabilities=[
                "treatment_planning",
                "guideline_recommendations",
                "risk_assessment",
                "patient_education"
            ],
            endpoint="/treatment-recommendation",
            system_prompt=SYSTEM_PROMPT,
            port=port
        )
    
    def process_task(self, content: Any, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process treatment recommendation task
        
        Args:
            content: Differential diagnosis data (dict) or combined data
            metadata: Task metadata
        
        Returns:
            Treatment recommendations and management plan
        """
        # Prepare input for OpenAI
        if isinstance(content, dict):
            input_data = json.dumps(content, indent=2)
        else:
            input_data = str(content)
        
        logger.info("Generating treatment recommendations...")
        
        try:
            response = self.openai_client.chat_completion_json(
                system_prompt=self.system_prompt,
                user_message=f"Generate comprehensive treatment recommendations based on the following differential diagnosis:\n\n{input_data}"
            )
            
            logger.info("Successfully generated treatment recommendations")
            return response
        
        except Exception as e:
            logger.error(f"Error generating treatment recommendations: {str(e)}")
            raise Exception(f"Failed to generate treatment recommendations: {str(e)}")

