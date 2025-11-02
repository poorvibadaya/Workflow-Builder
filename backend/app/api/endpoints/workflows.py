from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from app.core.database import get_db
from app.api.schemas import (
    WorkflowCreate, WorkflowUpdate, WorkflowResponse,
    WorkflowValidationResponse, ExecuteWorkflowRequest,
    ExecuteWorkflowResponse
)
from app.services.workflow_service import WorkflowService

router = APIRouter(prefix="/workflows", tags=["workflows"])


@router.post("/", response_model=WorkflowResponse)
async def create_workflow(
    workflow: WorkflowCreate,
    db: Session = Depends(get_db)
):
    """Create a new workflow."""
    service = WorkflowService(db)
    
    # Validate input
    if not workflow.nodes:
        raise HTTPException(
            status_code=400,
            detail={
                "message": "Workflow validation failed",
                "errors": ["Workflow must have at least one node"],
                "warnings": []
            }
        )
    
    # Validate workflow
    validation = service.validate_workflow(workflow.nodes, workflow.edges or [])
    if not validation["valid"]:
        error_details = {
            "message": "Workflow validation failed",
            "errors": validation["errors"],
            "warnings": validation["warnings"]
        }
        raise HTTPException(
            status_code=400,
            detail=error_details
        )
    
    try:
        return service.create_workflow(
            name=workflow.name,
            description=workflow.description,
            nodes=workflow.nodes,
            edges=workflow.edges or []
        )
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=500,
            detail=f"Error creating workflow: {str(e)}"
        )


@router.get("/", response_model=List[WorkflowResponse])
async def list_workflows(db: Session = Depends(get_db)):
    """List all workflows."""
    service = WorkflowService(db)
    return service.list_workflows()


@router.get("/{workflow_id}", response_model=WorkflowResponse)
async def get_workflow(workflow_id: int, db: Session = Depends(get_db)):
    """Get a workflow by ID."""
    service = WorkflowService(db)
    workflow = service.get_workflow(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return workflow


@router.put("/{workflow_id}", response_model=WorkflowResponse)
async def update_workflow(
    workflow_id: int,
    workflow: WorkflowUpdate,
    db: Session = Depends(get_db)
):
    """Update a workflow."""
    service = WorkflowService(db)
    
    # If nodes or edges are being updated, validate
    if workflow.nodes is not None or workflow.edges is not None:
        current_workflow = service.get_workflow(workflow_id)
        if not current_workflow:
            raise HTTPException(status_code=404, detail="Workflow not found")
        
        nodes = workflow.nodes if workflow.nodes is not None else current_workflow.nodes
        edges = workflow.edges if workflow.edges is not None else current_workflow.edges
        
        validation = service.validate_workflow(nodes, edges)
        if not validation["valid"]:
            raise HTTPException(
                status_code=400,
                detail=f"Invalid workflow: {', '.join(validation['errors'])}"
            )
    
    updated = service.update_workflow(
        workflow_id=workflow_id,
        name=workflow.name,
        description=workflow.description,
        nodes=workflow.nodes,
        edges=workflow.edges
    )
    
    if not updated:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    return updated


@router.delete("/{workflow_id}")
async def delete_workflow(workflow_id: int, db: Session = Depends(get_db)):
    """Delete a workflow."""
    service = WorkflowService(db)
    success = service.delete_workflow(workflow_id)
    if not success:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return {"message": "Workflow deleted successfully"}


@router.post("/{workflow_id}/validate", response_model=WorkflowValidationResponse)
async def validate_workflow(workflow_id: int, db: Session = Depends(get_db)):
    """Validate a workflow structure."""
    service = WorkflowService(db)
    workflow = service.get_workflow(workflow_id)
    if not workflow:
        raise HTTPException(status_code=404, detail="Workflow not found")
    
    return service.validate_workflow(workflow.nodes, workflow.edges)


@router.post("/{workflow_id}/execute", response_model=ExecuteWorkflowResponse)
async def execute_workflow(
    workflow_id: int,
    request: ExecuteWorkflowRequest,
    db: Session = Depends(get_db)
):
    """Execute a workflow with a query."""
    service = WorkflowService(db)
    
    try:
        result = await service.execute_workflow(
            workflow_id=workflow_id,
            query=request.query,
            session_id=request.session_id
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error executing workflow: {str(e)}")


@router.get("/{workflow_id}/sessions")
async def get_workflow_sessions(workflow_id: int, db: Session = Depends(get_db)):
    """Get all chat sessions for a workflow."""
    service = WorkflowService(db)
    sessions = service.get_chat_sessions(workflow_id)
    return sessions

