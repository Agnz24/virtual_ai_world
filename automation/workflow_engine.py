import json
import time
import schedule
from datetime import datetime, timedelta
from typing import Dict, List, Any, Callable
import threading
import logging
import sys
import os
from dataclasses import dataclass, asdict
from enum import Enum

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.enhanced_agents import EnhancedAgentCoordinator

class WorkflowStatus(Enum):
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    PAUSED = "paused"

@dataclass
class WorkflowStep:
    id: str
    name: str
    agent: str
    action: str
    parameters: Dict[str, Any]
    depends_on: List[str] = None
    condition: str = None
    retry_count: int = 0
    max_retries: int = 3

@dataclass
class WorkflowExecution:
    workflow_id: str
    execution_id: str
    status: WorkflowStatus
    started_at: datetime
    completed_at: datetime = None
    results: Dict[str, Any] = None
    error_message: str = None

class BusinessWorkflowEngine:
    """Advanced workflow automation engine for business processes"""
    
    def __init__(self):
        self.coordinator = EnhancedAgentCoordinator()
        self.workflows = {}
        self.executions = {}
        self.scheduled_workflows = {}
        self.running = False
        self.logger = logging.getLogger("WorkflowEngine")
        
        # Built-in workflow templates
        self._register_default_workflows()
    
    def _register_default_workflows(self):
        """Register default business workflow templates"""
        
        # Daily Business Report Workflow
        daily_report_workflow = {
            "id": "daily_business_report",
            "name": "Daily Business Report Generation",
            "description": "Automatically generate and distribute daily business reports",
            "schedule": "daily_at_09:00",
            "steps": [
                WorkflowStep(
                    id="collect_sales_data",
                    name="Collect Sales Metrics",
                    agent="sales",
                    action="generate_report",
                    parameters={"type": "daily_sales", "period": "yesterday"}
                ),
                WorkflowStep(
                    id="analyze_customer_metrics",
                    name="Analyze Customer Data",
                    agent="crm",
                    action="generate_report",
                    parameters={"type": "customer_summary", "period": "yesterday"},
                    depends_on=["collect_sales_data"]
                ),
                WorkflowStep(
                    id="market_intelligence",
                    name="Market Intelligence Update",
                    agent="strategy",
                    action="research",
                    parameters={"topic": "market_trends", "competitors": ["competitor1", "competitor2"]},
                    depends_on=["collect_sales_data"]
                ),
                WorkflowStep(
                    id="compile_report",
                    name="Compile Final Report",
                    agent="strategy",
                    action="compile_report",
                    parameters={"sources": ["sales_data", "customer_metrics", "market_intelligence"]},
                    depends_on=["analyze_customer_metrics", "market_intelligence"]
                ),
                WorkflowStep(
                    id="distribute_report",
                    name="Distribute Report",
                    agent="sales",
                    action="send_email",
                    parameters={
                        "recipients": ["management@company.com"],
                        "subject": "Daily Business Report - {date}",
                        "template": "daily_report"
                    },
                    depends_on=["compile_report"]
                )
            ]
        }
        
        # Lead Follow-up Workflow
        lead_followup_workflow = {
            "id": "lead_followup_automation",
            "name": "Automated Lead Follow-up",
            "description": "Automatically follow up with leads based on their stage",
            "trigger": "new_lead_added",
            "steps": [
                WorkflowStep(
                    id="qualify_lead",
                    name="Qualify New Lead",
                    agent="sales",
                    action="qualify_lead",
                    parameters={"criteria": "BANT", "scoring": True}
                ),
                WorkflowStep(
                    id="send_welcome_email",
                    name="Send Welcome Email",
                    agent="sales",
                    action="send_email",
                    parameters={
                        "template": "lead_welcome",
                        "delay_hours": 1
                    },
                    depends_on=["qualify_lead"],
                    condition="lead_score > 50"
                ),
                WorkflowStep(
                    id="schedule_followup",
                    name="Schedule Follow-up Call",
                    agent="sales",
                    action="schedule_task",
                    parameters={
                        "task_type": "follow_up_call",
                        "delay_days": 2
                    },
                    depends_on=["send_welcome_email"]
                ),
                WorkflowStep(
                    id="add_to_nurture_campaign",
                    name="Add to Nurture Campaign",
                    agent="sales",
                    action="add_to_campaign",
                    parameters={"campaign": "lead_nurture_sequence"},
                    depends_on=["qualify_lead"],
                    condition="lead_score <= 50"
                )
            ]
        }
        
        # Customer Churn Prevention Workflow
        churn_prevention_workflow = {
            "id": "churn_prevention",
            "name": "Customer Churn Prevention",
            "description": "Identify and proactively address customers at risk of churning",
            "schedule": "weekly_monday_10:00",
            "steps": [
                WorkflowStep(
                    id="analyze_churn_risk",
                    name="Analyze Customer Churn Risk",
                    agent="crm",
                    action="analyze_churn_risk",
                    parameters={"lookback_days": 30, "risk_threshold": 0.7}
                ),
                WorkflowStep(
                    id="segment_at_risk_customers",
                    name="Segment At-Risk Customers",
                    agent="crm",
                    action="segment_customers",
                    parameters={"criteria": "churn_risk", "segments": ["high_risk", "medium_risk"]},
                    depends_on=["analyze_churn_risk"]
                ),
                WorkflowStep(
                    id="create_retention_strategy",
                    name="Create Retention Strategy",
                    agent="strategy",
                    action="create_strategy",
                    parameters={"type": "customer_retention", "segments": "at_risk_customers"},
                    depends_on=["segment_at_risk_customers"]
                ),
                WorkflowStep(
                    id="personalized_outreach",
                    name="Execute Personalized Outreach",
                    agent="crm",
                    action="personalized_outreach",
                    parameters={"strategy": "retention_strategy", "channels": ["email", "phone"]},
                    depends_on=["create_retention_strategy"]
                ),
                WorkflowStep(
                    id="track_retention_success",
                    name="Track Retention Success",
                    agent="crm",
                    action="track_metrics",
                    parameters={"metrics": ["retention_rate", "satisfaction_improvement"]},
                    depends_on=["personalized_outreach"]
                )
            ]
        }
        
        # Register workflows
        self.register_workflow(daily_report_workflow)
        self.register_workflow(lead_followup_workflow)
        self.register_workflow(churn_prevention_workflow)
    
    def register_workflow(self, workflow_definition: Dict):
        """Register a new workflow"""
        workflow_id = workflow_definition["id"]
        self.workflows[workflow_id] = workflow_definition
        
        # Schedule if needed
        if "schedule" in workflow_definition:
            self._schedule_workflow(workflow_id, workflow_definition["schedule"])
        
        self.logger.info(f"Registered workflow: {workflow_definition['name']}")
    
    def _schedule_workflow(self, workflow_id: str, schedule_spec: str):
        """Schedule a workflow based on specification"""
        if schedule_spec == "daily_at_09:00":
            schedule.every().day.at("09:00").do(self.execute_workflow, workflow_id)
        elif schedule_spec == "weekly_monday_10:00":
            schedule.every().monday.at("10:00").do(self.execute_workflow, workflow_id)
        elif schedule_spec.startswith("every_"):
            # Parse custom schedules like "every_2_hours"
            parts = schedule_spec.split("_")
            if len(parts) >= 3:
                interval = int(parts[1])
                unit = parts[2]
                
                if unit == "hours":
                    schedule.every(interval).hours.do(self.execute_workflow, workflow_id)
                elif unit == "minutes":
                    schedule.every(interval).minutes.do(self.execute_workflow, workflow_id)
        
        self.scheduled_workflows[workflow_id] = schedule_spec
    
    def execute_workflow(self, workflow_id: str, input_data: Dict = None) -> str:
        """Execute a workflow"""
        if workflow_id not in self.workflows:
            raise ValueError(f"Workflow {workflow_id} not found")
        
        workflow = self.workflows[workflow_id]
        execution_id = f"{workflow_id}_{int(time.time())}"
        
        execution = WorkflowExecution(
            workflow_id=workflow_id,
            execution_id=execution_id,
            status=WorkflowStatus.RUNNING,
            started_at=datetime.now(),
            results={}
        )
        
        self.executions[execution_id] = execution
        
        try:
            self.logger.info(f"Starting workflow execution: {execution_id}")
            
            # Execute workflow steps
            step_results = {}
            steps = workflow["steps"]
            
            # Build dependency graph
            step_dict = {step.id: step for step in steps}
            completed_steps = set()
            
            while len(completed_steps) < len(steps):
                progress_made = False
                
                for step in steps:
                    if step.id in completed_steps:
                        continue
                    
                    # Check dependencies
                    if step.depends_on:
                        if not all(dep in completed_steps for dep in step.depends_on):
                            continue
                    
                    # Check conditions
                    if step.condition:
                        if not self._evaluate_condition(step.condition, step_results, input_data):
                            completed_steps.add(step.id)
                            continue
                    
                    # Execute step
                    try:
                        self.logger.info(f"Executing step: {step.name}")
                        result = self._execute_step(step, step_results, input_data)
                        step_results[step.id] = result
                        completed_steps.add(step.id)
                        progress_made = True
                        
                    except Exception as e:
                        if step.retry_count < step.max_retries:
                            step.retry_count += 1
                            self.logger.warning(f"Step {step.name} failed, retrying ({step.retry_count}/{step.max_retries})")
                            time.sleep(2 ** step.retry_count)  # Exponential backoff
                        else:
                            raise e
                
                if not progress_made:
                    raise Exception("Workflow deadlock: no progress made in current iteration")
            
            # Workflow completed successfully
            execution.status = WorkflowStatus.COMPLETED
            execution.completed_at = datetime.now()
            execution.results = step_results
            
            self.logger.info(f"Workflow execution completed: {execution_id}")
            
        except Exception as e:
            execution.status = WorkflowStatus.FAILED
            execution.error_message = str(e)
            execution.completed_at = datetime.now()
            
            self.logger.error(f"Workflow execution failed: {execution_id} - {str(e)}")
        
        return execution_id
    
    def _execute_step(self, step: WorkflowStep, step_results: Dict, input_data: Dict) -> Dict:
        """Execute a single workflow step"""
        agent_name = step.agent
        action = step.action
        parameters = step.parameters.copy()
        
        # Substitute variables in parameters
        parameters = self._substitute_variables(parameters, step_results, input_data)
        
        # Route to appropriate agent
        if agent_name in self.coordinator.agents:
            agent = self.coordinator.agents[agent_name]
            
            # Create action message
            action_message = f"Execute {action} with parameters: {json.dumps(parameters, indent=2)}"
            
            # Execute with agent
            response = agent.process_message(action_message)
            
            return {
                "success": True,
                "response": response,
                "parameters": parameters,
                "timestamp": datetime.now().isoformat()
            }
        else:
            raise ValueError(f"Agent {agent_name} not found")
    
    def _substitute_variables(self, obj: Any, step_results: Dict, input_data: Dict) -> Any:
        """Substitute variables in parameters"""
        if isinstance(obj, dict):
            return {k: self._substitute_variables(v, step_results, input_data) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [self._substitute_variables(item, step_results, input_data) for item in obj]
        elif isinstance(obj, str):
            # Simple variable substitution
            if obj.startswith("{") and obj.endswith("}"):
                var_name = obj[1:-1]
                
                # Check step results first
                if "." in var_name:
                    step_id, field = var_name.split(".", 1)
                    if step_id in step_results:
                        return step_results[step_id].get(field, obj)
                
                # Check input data
                if input_data and var_name in input_data:
                    return input_data[var_name]
                
                # Special variables
                if var_name == "date":
                    return datetime.now().strftime("%Y-%m-%d")
                elif var_name == "datetime":
                    return datetime.now().isoformat()
            
            return obj
        else:
            return obj
    
    def _evaluate_condition(self, condition: str, step_results: Dict, input_data: Dict) -> bool:
        """Evaluate a condition string"""
        try:
            # Simple condition evaluation
            # In production, use a more sophisticated parser
            
            # Substitute variables
            eval_condition = condition
            
            # Replace step result references
            for step_id, result in step_results.items():
                if isinstance(result, dict) and "response" in result:
                    eval_condition = eval_condition.replace(f"{step_id}.response", str(result["response"]))
            
            # Replace input data references
            if input_data:
                for key, value in input_data.items():
                    eval_condition = eval_condition.replace(key, str(value))
            
            # Simple evaluation (in production, use a safer evaluator)
            return eval(eval_condition)
            
        except Exception as e:
            self.logger.warning(f"Condition evaluation failed: {condition} - {str(e)}")
            return True  # Default to true if evaluation fails
    
    def get_workflow_status(self, execution_id: str) -> Dict:
        """Get status of workflow execution"""
        if execution_id not in self.executions:
            return {"error": "Execution not found"}
        
        execution = self.executions[execution_id]
        
        return {
            "execution_id": execution_id,
            "workflow_id": execution.workflow_id,
            "status": execution.status.value,
            "started_at": execution.started_at.isoformat(),
            "completed_at": execution.completed_at.isoformat() if execution.completed_at else None,
            "error_message": execution.error_message,
            "results_summary": len(execution.results) if execution.results else 0
        }
    
    def list_workflows(self) -> List[Dict]:
        """List all registered workflows"""
        return [
            {
                "id": wf_id,
                "name": wf["name"],
                "description": wf["description"],
                "steps_count": len(wf["steps"]),
                "scheduled": wf_id in self.scheduled_workflows,
                "schedule": self.scheduled_workflows.get(wf_id)
            }
            for wf_id, wf in self.workflows.items()
        ]
    
    def start_scheduler(self):
        """Start the workflow scheduler"""
        self.running = True
        
        def scheduler_thread():
            while self.running:
                schedule.run_pending()
                time.sleep(60)  # Check every minute
        
        thread = threading.Thread(target=scheduler_thread)
        thread.daemon = True
        thread.start()
        
        self.logger.info("Workflow scheduler started")
    
    def stop_scheduler(self):
        """Stop the workflow scheduler"""
        self.running = False
        self.logger.info("Workflow scheduler stopped")
    
    def create_custom_workflow(self, name: str, description: str, steps: List[Dict]) -> str:
        """Create a custom workflow from step definitions"""
        workflow_id = name.lower().replace(" ", "_")
        
        # Convert step dictionaries to WorkflowStep objects
        workflow_steps = []
        for step_def in steps:
            step = WorkflowStep(
                id=step_def["id"],
                name=step_def["name"],
                agent=step_def["agent"],
                action=step_def["action"],
                parameters=step_def.get("parameters", {}),
                depends_on=step_def.get("depends_on"),
                condition=step_def.get("condition")
            )
            workflow_steps.append(step)
        
        workflow_definition = {
            "id": workflow_id,
            "name": name,
            "description": description,
            "steps": workflow_steps
        }
        
        self.register_workflow(workflow_definition)
        
        return workflow_id

# Workflow management tool for agents
class WorkflowTool:
    """Workflow management tool for AI agents"""
    
    def __init__(self):
        self.engine = BusinessWorkflowEngine()
    
    def execute(self, params: Dict) -> Dict:
        operation = params.get("operation")
        
        if operation == "execute":
            workflow_id = params.get("workflow_id")
            input_data = params.get("input_data", {})
            
            try:
                execution_id = self.engine.execute_workflow(workflow_id, input_data)
                return {
                    "success": True,
                    "execution_id": execution_id,
                    "message": f"Workflow {workflow_id} started"
                }
            except Exception as e:
                return {"error": str(e)}
        
        elif operation == "status":
            execution_id = params.get("execution_id")
            return self.engine.get_workflow_status(execution_id)
        
        elif operation == "list":
            workflows = self.engine.list_workflows()
            return {"success": True, "workflows": workflows}
        
        elif operation == "create":
            name = params.get("name")
            description = params.get("description", "")
            steps = params.get("steps", [])
            
            try:
                workflow_id = self.engine.create_custom_workflow(name, description, steps)
                return {
                    "success": True,
                    "workflow_id": workflow_id,
                    "message": f"Workflow '{name}' created successfully"
                }
            except Exception as e:
                return {"error": str(e)}
        
        elif operation == "start_scheduler":
            self.engine.start_scheduler()
            return {"success": True, "message": "Workflow scheduler started"}
        
        elif operation == "stop_scheduler":
            self.engine.stop_scheduler()
            return {"success": True, "message": "Workflow scheduler stopped"}
        
        return {"error": "Unknown workflow operation"}

if __name__ == "__main__":
    print("🔄 Testing Business Workflow Engine")
    print("=" * 40)
    
    # Initialize workflow engine
    engine = BusinessWorkflowEngine()
    
    # List available workflows
    workflows = engine.list_workflows()
    print(f"✅ Available workflows: {len(workflows)}")
    
    for wf in workflows:
        print(f"  - {wf['name']}: {wf['steps_count']} steps")
    
    # Test workflow execution
    print("\n🚀 Testing workflow execution...")
    try:
        execution_id = engine.execute_workflow("daily_business_report", {"date": "2024-01-15"})
        print(f"✅ Workflow started: {execution_id}")
        
        # Check status
        time.sleep(2)
        status = engine.get_workflow_status(execution_id)
        print(f"✅ Workflow status: {status['status']}")
        
    except Exception as e:
        print(f"❌ Workflow test failed: {str(e)}")
    
    print("\nWorkflow engine test complete!")
