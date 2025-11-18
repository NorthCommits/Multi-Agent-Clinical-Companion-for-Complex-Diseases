"""
Coordinator Agent - Orchestrates multi-agent clinical diagnosis workflow
"""
import json
import uuid
from typing import Dict, Any, List, Optional
from pathlib import Path
from src.agents.base_agent import BaseAgent
from src.protocol.a2a_protocol import A2AClient
from src.protocol.agent_card import AgentCard
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


SYSTEM_PROMPT = """You are the Coordinator Agent in a multi-agent clinical diagnosis system. 

Your role is to orchestrate the workflow between specialized medical agents using the A2A protocol.

Your responsibilities:
1. Receive patient symptom descriptions
2. Coordinate with 4 specialized agents in sequence
3. Aggregate their responses into a coherent clinical analysis
4. Present a comprehensive report

Workflow sequence:
1. Send to Symptom Analyzer → receive structured symptoms
2. Send to Medical Literature Agent → receive possible conditions
3. Send to Differential Diagnosis Agent → receive ranked diagnoses
4. Send to Treatment Recommendation Agent → receive treatment plan
5. Aggregate all responses into final report

Always maintain professional medical tone and include appropriate disclaimers."""


class CoordinatorAgent(BaseAgent):
    """Coordinator agent that orchestrates the diagnostic workflow"""
    
    def __init__(self, port: int = 8000):
        super().__init__(
            name="CoordinatorAgent",
            description="Orchestrates multi-agent clinical diagnosis workflow",
            capabilities=[
                "workflow_orchestration",
                "agent_discovery",
                "result_aggregation"
            ],
            endpoint="/coordinator",
            system_prompt=SYSTEM_PROMPT,
            port=port
        )
        
        self.agent_registry: Dict[str, AgentCard] = {}
        # Use longer timeout for agent-to-agent communication (OpenAI calls can take time)
        self.a2a_client = A2AClient(timeout=120, max_retries=3)
        self._load_agent_registry()
    
    def _load_agent_registry(self):
        """Load agent registry from configuration file"""
        registry_path = Path("config/agent_registry.json")
        if not registry_path.exists():
            logger.warning("Agent registry not found, using default endpoints")
            return
        
        try:
            with open(registry_path, "r") as f:
                registry_data = json.load(f)
            
            for agent_data in registry_data.get("agents", []):
                if agent_data["name"] != "CoordinatorAgent":
                    agent_card = AgentCard(**agent_data)
                    self.agent_registry[agent_card.name] = agent_card
                    logger.info(f"Registered agent: {agent_card.name}")
        
        except Exception as e:
            logger.error(f"Error loading agent registry: {str(e)}")
    
    def discover_agents(self) -> Dict[str, bool]:
        """
        Discover and verify all agents are available
        
        Returns:
            Dictionary mapping agent names to availability status
        """
        availability = {}
        for name, agent_card in self.agent_registry.items():
            try:
                health_endpoint = agent_card.health_check_endpoint
                if health_endpoint:
                    response = self.a2a_client.client.get(health_endpoint)
                    availability[name] = response.status_code == 200
                else:
                    availability[name] = False
            except Exception as e:
                logger.warning(f"Agent {name} not available: {str(e)}")
                availability[name] = False
        
        return availability
    
    def orchestrate_diagnosis(self, symptom_description: str) -> Dict[str, Any]:
        """
        Orchestrate the complete diagnostic workflow
        
        Args:
            symptom_description: Raw symptom description from user
        
        Returns:
            Comprehensive clinical analysis report
        """
        workflow_id = str(uuid.uuid4())
        logger.info(f"Starting diagnostic workflow {workflow_id}")
        
        results = {
            "workflow_id": workflow_id,
            "symptom_description": symptom_description,
            "structured_symptoms": None,
            "possible_conditions": None,
            "differential_diagnosis": None,
            "treatment_recommendations": None,
            "errors": []
        }
        
        try:
            # Step 1: Symptom Analysis
            logger.info("Step 1: Analyzing symptoms...")
            symptom_agent = self.agent_registry.get("SymptomAnalyzerAgent")
            if not symptom_agent:
                raise Exception("SymptomAnalyzerAgent not found in registry")
            
            task_id = str(uuid.uuid4())
            response = self.a2a_client.send_message(
                endpoint=symptom_agent.endpoint,
                task_id=task_id,
                content=symptom_description
            )
            
            artifact = response.get("artifact", {}).get("content", {})
            results["structured_symptoms"] = artifact
            logger.info("Step 1 completed: Symptoms structured")
            
            # Step 2: Medical Literature Consultation
            logger.info("Step 2: Consulting medical literature...")
            literature_agent = self.agent_registry.get("MedicalLiteratureAgent")
            if not literature_agent:
                raise Exception("MedicalLiteratureAgent not found in registry")
            
            task_id = str(uuid.uuid4())
            response = self.a2a_client.send_message(
                endpoint=literature_agent.endpoint,
                task_id=task_id,
                content=artifact
            )
            
            artifact = response.get("artifact", {}).get("content", {})
            results["possible_conditions"] = artifact
            logger.info("Step 2 completed: Medical literature consulted")
            
            # Step 3: Differential Diagnosis
            logger.info("Step 3: Generating differential diagnosis...")
            diagnosis_agent = self.agent_registry.get("DifferentialDiagnosisAgent")
            if not diagnosis_agent:
                raise Exception("DifferentialDiagnosisAgent not found in registry")
            
            # Combine symptoms and possible conditions for diagnosis agent
            diagnosis_input = {
                "structured_symptoms": results["structured_symptoms"],
                "possible_conditions": results["possible_conditions"]
            }
            
            task_id = str(uuid.uuid4())
            response = self.a2a_client.send_message(
                endpoint=diagnosis_agent.endpoint,
                task_id=task_id,
                content=diagnosis_input
            )
            
            artifact = response.get("artifact", {}).get("content", {})
            results["differential_diagnosis"] = artifact
            logger.info("Step 3 completed: Differential diagnosis generated")
            
            # Step 4: Treatment Recommendations
            logger.info("Step 4: Generating treatment recommendations...")
            treatment_agent = self.agent_registry.get("TreatmentRecommendationAgent")
            if not treatment_agent:
                raise Exception("TreatmentRecommendationAgent not found in registry")
            
            # Combine all data for treatment agent
            treatment_input = {
                "differential_diagnosis": results["differential_diagnosis"],
                "structured_symptoms": results["structured_symptoms"]
            }
            
            task_id = str(uuid.uuid4())
            response = self.a2a_client.send_message(
                endpoint=treatment_agent.endpoint,
                task_id=task_id,
                content=treatment_input
            )
            
            artifact = response.get("artifact", {}).get("content", {})
            results["treatment_recommendations"] = artifact
            logger.info("Step 4 completed: Treatment recommendations generated")
            
            # Step 5: Aggregate final report
            logger.info("Step 5: Aggregating final report...")
            final_report = self._aggregate_report(results)
            logger.info("Workflow completed successfully")
            
            return final_report
        
        except Exception as e:
            logger.error(f"Error in workflow orchestration: {str(e)}")
            results["errors"].append(str(e))
            return results
    
    def _aggregate_report(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Aggregate all agent responses into final comprehensive report
        
        Args:
            results: Results from all agents
        
        Returns:
            Final aggregated report
        """
        return {
            "workflow_id": results["workflow_id"],
            "symptom_summary": results.get("structured_symptoms", {}),
            "possible_conditions": results.get("possible_conditions", {}),
            "differential_diagnosis": results.get("differential_diagnosis", {}),
            "treatment_recommendations": results.get("treatment_recommendations", {}),
            "errors": results.get("errors", []),
            "metadata": {
                "analysis_complete": len(results.get("errors", [])) == 0,
                "agents_consulted": [
                    "SymptomAnalyzerAgent",
                    "MedicalLiteratureAgent",
                    "DifferentialDiagnosisAgent",
                    "TreatmentRecommendationAgent"
                ]
            }
        }
    
    def process_task(self, content: Any, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process coordinator task (orchestrate diagnosis)
        
        Args:
            content: Symptom description or workflow request
            metadata: Task metadata
        
        Returns:
            Final aggregated report
        """
        # Extract symptom description
        if isinstance(content, dict):
            symptom_description = content.get("symptom_description", str(content))
        else:
            symptom_description = str(content)
        
        return self.orchestrate_diagnosis(symptom_description)

