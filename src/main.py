"""
Main entry point for the Clinical Companion Multi-Agent System
"""
import os
import sys
import signal
import multiprocessing
import time
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from dotenv import load_dotenv
from src.agents.coordinator import CoordinatorAgent
from src.agents.symptom_analyzer import SymptomAnalyzerAgent
from src.agents.medical_literature import MedicalLiteratureAgent
from src.agents.differential_diagnosis import DifferentialDiagnosisAgent
from src.agents.treatment_recommendation import TreatmentRecommendationAgent
from src.cli.interface import CLIInterface
from src.utils.logger import setup_logger

# Load environment variables from project root
env_path = project_root / ".env"
load_dotenv(dotenv_path=env_path)

logger = setup_logger(__name__)


def start_agent(agent_class, port, agent_name):
    """
    Start an agent server in a separate process
    
    Args:
        agent_class: Agent class to instantiate
        port: Port to run on
        agent_name: Name of the agent for logging
    """
    try:
        agent = agent_class(port=port)
        logger.info(f"Starting {agent_name} on port {port}")
        agent.run(host="0.0.0.0")
    except Exception as e:
        logger.error(f"Error starting {agent_name}: {str(e)}")
        sys.exit(1)


def start_all_agents():
    """
    Start all agent servers in separate processes
    
    Returns:
        List of process objects
    """
    processes = []
    
    # Get ports from environment
    coordinator_port = int(os.getenv("COORDINATOR_PORT", "8000"))
    symptom_port = int(os.getenv("SYMPTOM_ANALYZER_PORT", "8001"))
    literature_port = int(os.getenv("MEDICAL_LITERATURE_PORT", "8002"))
    diagnosis_port = int(os.getenv("DIFFERENTIAL_DIAGNOSIS_PORT", "8003"))
    treatment_port = int(os.getenv("TREATMENT_RECOMMENDATION_PORT", "8004"))
    
    # Start each agent in a separate process
    agents = [
        (CoordinatorAgent, coordinator_port, "CoordinatorAgent"),
        (SymptomAnalyzerAgent, symptom_port, "SymptomAnalyzerAgent"),
        (MedicalLiteratureAgent, literature_port, "MedicalLiteratureAgent"),
        (DifferentialDiagnosisAgent, diagnosis_port, "DifferentialDiagnosisAgent"),
        (TreatmentRecommendationAgent, treatment_port, "TreatmentRecommendationAgent"),
    ]
    
    for agent_class, port, name in agents:
        process = multiprocessing.Process(
            target=start_agent,
            args=(agent_class, port, name),
            daemon=True
        )
        process.start()
        processes.append(process)
        time.sleep(1)  # Stagger startup
    
    return processes


def wait_for_agents(ports, timeout=30):
    """
    Wait for all agents to be ready
    
    Args:
        ports: List of ports to check
        timeout: Maximum time to wait in seconds
    
    Returns:
        True if all agents are ready, False otherwise
    """
    import httpx
    
    start_time = time.time()
    while time.time() - start_time < timeout:
        all_ready = True
        for port in ports:
            try:
                response = httpx.get(f"http://localhost:{port}/health", timeout=2)
                if response.status_code != 200:
                    all_ready = False
                    break
            except Exception:
                all_ready = False
                break
        
        if all_ready:
            return True
        
        time.sleep(1)
    
    return False


def main():
    """Main entry point"""
    # Change to project root directory
    os.chdir(project_root)
    
    print("=" * 70)
    print("Multi-Agent Clinical Companion System")
    print("Starting all agents...")
    print("=" * 70)
    
    # Check for OpenAI API key
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OPENAI_API_KEY not found in environment variables")
        print("Please create a .env file with your OpenAI API key")
        sys.exit(1)
    
    # Start all agents
    processes = start_all_agents()
    
    # Wait for agents to be ready
    ports = [8000, 8001, 8002, 8003, 8004]
    print("\nWaiting for agents to start...")
    
    if wait_for_agents(ports):
        print("✓ All agents started successfully!")
        print("\n" + "=" * 70)
        print("Starting CLI interface...")
        print("=" * 70 + "\n")
        
        # Start CLI
        cli = CLIInterface()
        try:
            cli.run()
        except KeyboardInterrupt:
            print("\n\nShutting down...")
        finally:
            # Cleanup
            for process in processes:
                process.terminate()
                process.join(timeout=5)
                if process.is_alive():
                    process.kill()
    else:
        print("ERROR: Agents failed to start within timeout period")
        for process in processes:
            process.terminate()
            process.join(timeout=5)
            if process.is_alive():
                process.kill()
        sys.exit(1)


if __name__ == "__main__":
    # Set multiprocessing start method for compatibility
    if sys.platform != "win32":
        multiprocessing.set_start_method("spawn", force=True)
    
    main()

