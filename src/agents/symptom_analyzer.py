"""
Symptom Analyzer Agent - Extracts and structures clinical symptoms
"""
import json
from typing import Dict, Any
from src.agents.base_agent import BaseAgent
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


SYSTEM_PROMPT = """You are an expert Symptom Analyzer Agent specializing in converting natural language patient descriptions into structured clinical data.

Your task:
1. Extract ALL symptoms mentioned in the patient's description
2. Classify each symptom as primary (main complaint) or secondary (associated)
3. For each symptom, identify:
   - Severity (mild/moderate/severe)
   - Duration (how long present)
   - Location (anatomical site if applicable)
   - Characteristics (quality, pattern, triggers)
   - Timing (constant, intermittent, progressive)
4. Extract patient demographics (age, gender if mentioned)
5. Note any mentioned medical history or medications

Output must be in structured JSON format as specified. Be thorough but precise. If information is not provided, mark as "not specified" rather than making assumptions.

Output format:
{
  "primary_symptoms": [
    {
      "symptom": "symptom_name",
      "severity": "mild|moderate|severe",
      "duration": "duration_description",
      "location": "anatomical_location",
      "characteristics": "description"
    }
  ],
  "secondary_symptoms": [
    {
      "symptom": "symptom_name",
      "severity": "mild|moderate|severe",
      "location": "location_if_applicable",
      "onset": "onset_description",
      "trigger": "trigger_if_applicable"
    }
  ],
  "patient_context": {
    "age": "age_number_or_not_specified",
    "gender": "gender_or_not_specified",
    "medical_history": "history_or_none_mentioned"
  },
  "timeline": "overall_timeline_description",
  "quality_of_life_impact": "impact_description"
}"""


class SymptomAnalyzerAgent(BaseAgent):
    """Agent that extracts and structures symptoms from natural language"""
    
    def __init__(self, port: int = 8001):
        super().__init__(
            name="SymptomAnalyzerAgent",
            description="Extracts and structures clinical symptoms from natural language",
            capabilities=[
                "symptom_extraction",
                "clinical_structuring",
                "severity_assessment"
            ],
            endpoint="/symptom-analyzer",
            system_prompt=SYSTEM_PROMPT,
            port=port
        )
    
    def process_task(self, content: Any, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process symptom analysis task
        
        Args:
            content: Raw symptom description (string or dict)
            metadata: Task metadata
        
        Returns:
            Structured symptom data
        """
        # Extract text content
        if isinstance(content, dict):
            symptom_text = content.get("text", str(content))
        else:
            symptom_text = str(content)
        
        logger.info(f"Analyzing symptoms: {symptom_text[:100]}...")
        
        # Call OpenAI to structure symptoms
        try:
            response = self.openai_client.chat_completion_json(
                system_prompt=self.system_prompt,
                user_message=f"Analyze and structure the following patient symptom description:\n\n{symptom_text}"
            )
            
            logger.info("Successfully structured symptoms")
            return response
        
        except Exception as e:
            logger.error(f"Error processing symptoms: {str(e)}")
            raise Exception(f"Failed to analyze symptoms: {str(e)}")

