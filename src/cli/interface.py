"""
CLI interface for the Clinical Companion system using Rich
"""
import json
import uuid
from datetime import datetime
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.prompt import Prompt
from rich.text import Text
from rich.markdown import Markdown
import httpx
from src.protocol.a2a_protocol import A2AClient
from src.utils.logger import setup_logger

logger = setup_logger(__name__)
console = Console()


class CLIInterface:
    """CLI interface for the Clinical Companion system"""
    
    def __init__(self, coordinator_endpoint: str = "http://localhost:8000/coordinator"):
        """
        Initialize CLI interface
        
        Args:
            coordinator_endpoint: Coordinator agent endpoint
        """
        self.coordinator_endpoint = coordinator_endpoint
        # Use longer timeout for coordinator calls (which trigger multiple agent calls)
        self.a2a_client = A2AClient(timeout=180, max_retries=3)
    
    def show_welcome(self):
        """Display welcome screen"""
        welcome_text = """
╔═══════════════════════════════════════════════════════════════╗
║                                                               ║
║   🏥  Multi-Agent Clinical Companion System                  ║
║                                                               ║
║   Version 1.0.0                                              ║
║   Powered by A2A Protocol & OpenAI GPT-4                     ║
║                                                               ║
╚═══════════════════════════════════════════════════════════════╝
"""
        console.print(welcome_text, style="bold cyan")
        
        disclaimer = """
⚕️  MEDICAL DISCLAIMER
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
This system provides AI-assisted clinical analysis for educational
and informational purposes only. It is NOT a substitute for 
professional medical advice, diagnosis, or treatment.

Always seek the advice of qualified healthcare providers with any
questions regarding medical conditions. Never disregard professional
medical advice or delay seeking it because of information from this
system.

In case of emergency, call 911 or your local emergency number
immediately.
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
"""
        console.print(Panel(disclaimer, border_style="yellow", title="⚠️  Important"))
        console.print()
        Prompt.ask("[bold]Press ENTER to continue[/bold]", default="")
        console.clear()
    
    def get_symptom_input(self) -> str:
        """
        Get symptom description from user
        
        Returns:
            Symptom description text
        """
        console.print(Panel.fit(
            "[bold]SYMPTOM DESCRIPTION[/bold]",
            border_style="cyan"
        ))
        console.print()
        console.print("Please provide a detailed description of the symptoms.")
        console.print("Include:")
        console.print("  • Main symptoms and their severity")
        console.print("  • How long symptoms have been present")
        console.print("  • Any triggers or patterns noticed")
        console.print("  • Patient age and relevant medical history")
        console.print("  • Any other relevant information")
        console.print()
        example_text = (
            "Example: \"I've been experiencing severe headaches for 2 weeks, "
            "along with blurred vision in my right eye. The headaches "
            "are constant and worsen when I stand up. I'm 45 years old "
            "and have no significant medical history.\""
        )
        console.print(f"[dim]{example_text}[/dim]")
        console.print()
        
        while True:
            symptoms = Prompt.ask(
                "[bold]Enter symptoms[/bold] (minimum 50 characters)",
                default=""
            )
            if len(symptoms.strip()) >= 50:
                return symptoms.strip()
            else:
                console.print("[red]Please provide at least 50 characters of description.[/red]")
    
    def show_processing(self):
        """Show processing screen with progress"""
        console.print(Panel.fit(
            "[bold]ANALYZING YOUR SYMPTOMS[/bold]",
            border_style="cyan"
        ))
        console.print()
        console.print("Please wait while our multi-agent system analyzes your symptoms...")
        console.print()
    
    def analyze_symptoms(self, symptom_description: str) -> dict:
        """
        Send symptoms to coordinator and get analysis
        
        Args:
            symptom_description: User's symptom description
        
        Returns:
            Analysis results
        """
        try:
            task_id = str(uuid.uuid4())
            response = self.a2a_client.send_message(
                endpoint=self.coordinator_endpoint,
                task_id=task_id,
                content=symptom_description
            )
            
            artifact = response.get("artifact", {}).get("content", {})
            return artifact
        
        except Exception as e:
            logger.error(f"Error analyzing symptoms: {str(e)}")
            console.print(f"[red]Error: {str(e)}[/red]")
            raise
    
    def display_results(self, results: dict):
        """
        Display analysis results in formatted format
        
        Args:
            results: Analysis results from coordinator
        """
        console.clear()
        console.print(Panel.fit(
            "[bold]CLINICAL ANALYSIS RESULTS[/bold]",
            border_style="green"
        ))
        console.print()
        
        # Metadata
        workflow_id = results.get("workflow_id", "Unknown")
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        console.print(f"[dim]Generated: {timestamp} | Analysis ID: {workflow_id}[/dim]")
        console.print()
        
        # Symptom Summary
        symptom_summary = results.get("symptom_summary", {})
        if symptom_summary:
            self._display_symptom_summary(symptom_summary)
        
        # Possible Conditions
        possible_conditions = results.get("possible_conditions", {})
        if possible_conditions:
            self._display_possible_conditions(possible_conditions)
        
        # Differential Diagnosis
        differential = results.get("differential_diagnosis", {})
        if differential:
            self._display_differential_diagnosis(differential)
        
        # Treatment Recommendations
        treatment = results.get("treatment_recommendations", {})
        if treatment:
            self._display_treatment_recommendations(treatment)
        
        # Errors
        errors = results.get("errors", [])
        if errors:
            console.print()
            console.print(Panel(
                "\n".join([f"• {error}" for error in errors]),
                title="[red]Errors[/red]",
                border_style="red"
            ))
    
    def _display_symptom_summary(self, summary: dict):
        """Display symptom summary section"""
        console.print(Panel.fit(
            "[bold]📋 SYMPTOM SUMMARY[/bold]",
            border_style="blue"
        ))
        
        primary = summary.get("primary_symptoms", [])
        if primary:
            console.print("\n[bold]Primary Symptoms:[/bold]")
            for symptom in primary:
                symptom_name = symptom.get("symptom", "Unknown")
                severity = symptom.get("severity", "N/A")
                duration = symptom.get("duration", "N/A")
                location = symptom.get("location", "")
                console.print(f"  • {symptom_name.title()} (Severity: {severity}, Duration: {duration})")
                if location:
                    console.print(f"    Location: {location}")
        
        secondary = summary.get("secondary_symptoms", [])
        if secondary:
            console.print("\n[bold]Secondary Symptoms:[/bold]")
            for symptom in secondary:
                symptom_name = symptom.get("symptom", "Unknown")
                console.print(f"  • {symptom_name.title()}")
        
        patient_context = summary.get("patient_context", {})
        if patient_context:
            console.print("\n[bold]Patient Context:[/bold]")
            age = patient_context.get("age", "Not specified")
            gender = patient_context.get("gender", "Not specified")
            console.print(f"  • Age: {age}")
            console.print(f"  • Gender: {gender}")
        
        console.print()
    
    def _display_possible_conditions(self, conditions_data: dict):
        """Display possible conditions section"""
        console.print(Panel.fit(
            "[bold]🔍 POSSIBLE CONDITIONS (from Medical Literature)[/bold]",
            border_style="blue"
        ))
        
        conditions = conditions_data.get("possible_conditions", [])
        for i, condition in enumerate(conditions[:5], 1):  # Show top 5
            name = condition.get("condition", "Unknown")
            match_score = condition.get("match_score", 0)
            prevalence = condition.get("prevalence", "Unknown")
            matching_symptoms = condition.get("matching_symptoms", [])
            
            console.print(f"\n[bold]{i}. {name}[/bold]")
            console.print(f"   Match Score: {match_score*100:.0f}% | Prevalence: {prevalence}")
            if matching_symptoms:
                console.print(f"   Matching Symptoms: {', '.join(matching_symptoms)}")
        
        console.print()
    
    def _display_differential_diagnosis(self, diagnosis: dict):
        """Display differential diagnosis section"""
        console.print(Panel.fit(
            "[bold]🏥 DIFFERENTIAL DIAGNOSIS (Ranked by Probability)[/bold]",
            border_style="blue"
        ))
        
        differentials = diagnosis.get("differential_diagnosis", [])
        if not differentials:
            console.print("[dim]No differential diagnoses generated.[/dim]")
            console.print()
            return
        
        table = Table(show_header=True, header_style="bold")
        table.add_column("#", style="dim", width=3)
        table.add_column("Diagnosis", width=30)
        table.add_column("Probability", width=15)
        table.add_column("Urgency", width=12)
        
        for i, diff in enumerate(differentials[:5], 1):  # Show top 5
            diagnosis_name = diff.get("diagnosis", "Unknown")
            probability = diff.get("probability", "Unknown")
            urgency = diff.get("urgency", "Unknown")
            
            table.add_row(
                str(i),
                diagnosis_name,
                probability,
                urgency
            )
        
        console.print(table)
        console.print()
        
        # Show details for top diagnosis
        if differentials:
            top_diagnosis = differentials[0]
            console.print(f"[bold]Top Diagnosis: {top_diagnosis.get('diagnosis', 'Unknown')}[/bold]")
            
            supporting = top_diagnosis.get("supporting_evidence", [])
            if supporting:
                console.print("\n[bold]Supporting Evidence:[/bold]")
                for evidence in supporting[:3]:
                    console.print(f"  • {evidence}")
            
            next_steps = top_diagnosis.get("next_steps", [])
            if next_steps:
                console.print("\n[bold]Recommended Next Steps:[/bold]")
                for step in next_steps[:3]:
                    console.print(f"  • {step}")
        
        console.print()
    
    def _display_treatment_recommendations(self, treatment: dict):
        """Display treatment recommendations section"""
        console.print(Panel.fit(
            "[bold]💊 TREATMENT RECOMMENDATIONS[/bold]",
            border_style="blue"
        ))
        
        # Immediate actions
        immediate = treatment.get("immediate_actions", [])
        if immediate:
            console.print("\n[bold]Immediate Actions:[/bold]")
            for action in immediate[:3]:
                action_text = action.get("action", "Unknown")
                timeframe = action.get("timeframe", "")
                priority = action.get("priority", "")
                console.print(f"  • {action_text}")
                if timeframe:
                    console.print(f"    Timeframe: {timeframe}")
                if priority:
                    console.print(f"    Priority: {priority}")
        
        # Warning signs
        warnings = treatment.get("warning_signs_requiring_er_visit", [])
        if warnings:
            console.print("\n[bold]⚠️  Warning Signs Requiring Emergency Care:[/bold]")
            for warning in warnings[:5]:
                symptom = warning.get("symptom", "Unknown")
                description = warning.get("description", "")
                console.print(f"  • {symptom}: {description}")
        
        # Specialist referrals
        referrals = treatment.get("specialist_referrals", [])
        if referrals:
            console.print("\n[bold]Specialist Referrals:[/bold]")
            for referral in referrals[:3]:
                specialty = referral.get("specialty", "Unknown")
                urgency = referral.get("urgency", "")
                reason = referral.get("reason", "")
                console.print(f"  • {specialty} ({urgency})")
                console.print(f"    Reason: {reason}")
        
        console.print()
    
    def save_results(self, results: dict, filename: Optional[str] = None) -> str:
        """
        Save results to JSON file
        
        Args:
            results: Analysis results
            filename: Optional filename (defaults to workflow_id)
        
        Returns:
            Path to saved file
        """
        if not filename:
            workflow_id = results.get("workflow_id", "unknown")
            filename = f"analysis_{workflow_id[:8]}.json"
        
        output_dir = Path("output")
        output_dir.mkdir(exist_ok=True)
        
        filepath = output_dir / filename
        with open(filepath, "w") as f:
            json.dump(results, f, indent=2, default=str)
        
        console.print(f"[green]Results saved to: {filepath}[/green]")
        return str(filepath)
    
    def run(self):
        """Run the CLI interface"""
        try:
            self.show_welcome()
            
            while True:
                symptom_description = self.get_symptom_input()
                
                self.show_processing()
                
                with Progress(
                    SpinnerColumn(),
                    TextColumn("[progress.description]{task.description}"),
                    console=console
                ) as progress:
                    task = progress.add_task("Analyzing symptoms...", total=None)
                    
                    try:
                        results = self.analyze_symptoms(symptom_description)
                        progress.update(task, completed=True)
                    except Exception as e:
                        console.print(f"[red]Error: {str(e)}[/red]")
                        continue
                
                self.display_results(results)
                
                # Ask if user wants to save
                save = Prompt.ask(
                    "\n[bold]Save results to file?[/bold]",
                    choices=["y", "n"],
                    default="n"
                )
                if save == "y":
                    self.save_results(results)
                
                # Ask if user wants to continue
                continue_analysis = Prompt.ask(
                    "\n[bold]Analyze another case?[/bold]",
                    choices=["y", "n"],
                    default="n"
                )
                if continue_analysis == "n":
                    console.print("\n[bold]Thank you for using the Clinical Companion System![/bold]")
                    break
                
                console.clear()
        
        except KeyboardInterrupt:
            console.print("\n\n[yellow]Interrupted by user. Exiting...[/yellow]")
        except Exception as e:
            error_msg = str(e)
            console.print(f"\n[red]Unexpected error: {error_msg}[/red]")
            logger.exception("Unexpected error in CLI")

