from typing import Dict, List, Any, Optional
from sqlalchemy.orm import Session
from app.models.workflow import Workflow, ChatSession, ChatMessage
from app.services.document_service import DocumentService
from app.services.llm_service import LLMService
from app.services.web_search_service import WebSearchService


class WorkflowService:
    def __init__(self, db: Session):
        self.db = db
        self.document_service = DocumentService(db)
        self.llm_service = LLMService()
        self.web_search_service = WebSearchService()
    
    def create_workflow(
        self,
        name: str,
        description: Optional[str],
        nodes: List[Dict],
        edges: List[Dict]
    ) -> Workflow:
        """Create a new workflow."""
        workflow = Workflow(
            name=name,
            description=description,
            nodes=nodes,
            edges=edges
        )
        self.db.add(workflow)
        self.db.commit()
        self.db.refresh(workflow)
        return workflow
    
    def get_workflow(self, workflow_id: int) -> Optional[Workflow]:
        """Get workflow by ID."""
        return self.db.query(Workflow).filter(Workflow.id == workflow_id).first()
    
    def list_workflows(self) -> List[Workflow]:
        """List all workflows."""
        return self.db.query(Workflow).all()
    
    def update_workflow(
        self,
        workflow_id: int,
        name: Optional[str] = None,
        description: Optional[str] = None,
        nodes: Optional[List[Dict]] = None,
        edges: Optional[List[Dict]] = None
    ) -> Optional[Workflow]:
        """Update a workflow."""
        workflow = self.get_workflow(workflow_id)
        if not workflow:
            return None
        
        if name is not None:
            workflow.name = name
        if description is not None:
            workflow.description = description
        if nodes is not None:
            workflow.nodes = nodes
        if edges is not None:
            workflow.edges = edges
        
        self.db.commit()
        self.db.refresh(workflow)
        return workflow
    
    def delete_workflow(self, workflow_id: int) -> bool:
        """Delete a workflow."""
        workflow = self.get_workflow(workflow_id)
        if workflow:
            self.db.delete(workflow)
            self.db.commit()
            return True
        return False
    
    def validate_workflow(self, nodes: List[Dict], edges: List[Dict]) -> Dict[str, Any]:
        """Validate workflow structure."""
        errors = []
        warnings = []
        
        # Check if nodes and edges are provided
        if not nodes or len(nodes) == 0:
            errors.append("Workflow must have at least one node")
            return {
                "valid": False,
                "errors": errors,
                "warnings": warnings
            }
        
        if not isinstance(edges, list):
            edges = []
        
        # Check for required node types
        node_types = {node.get("type") for node in nodes if node.get("type")}
        required_types = {"userQuery", "output"}
        
        for required_type in required_types:
            if required_type not in node_types:
                errors.append(f"Missing required node type: {required_type}")
        
        # Only check connections if we have edges
        if edges:
            source_nodes = {edge.get("source") for edge in edges if edge.get("source")}
            target_nodes = {edge.get("target") for edge in edges if edge.get("target")}
            
            # User Query should have outgoing edges (only if User Query exists)
            user_query_nodes = [n for n in nodes if n.get("type") == "userQuery"]
            if user_query_nodes:
                user_query_id = user_query_nodes[0].get("id")
                if user_query_id and user_query_id not in source_nodes:
                    errors.append("User Query node must have outgoing connections")
            
            # Output should have incoming edges (only if Output exists)
            output_nodes = [n for n in nodes if n.get("type") == "output"]
            if output_nodes:
                output_id = output_nodes[0].get("id")
                if output_id and output_id not in target_nodes:
                    errors.append("Output node must have incoming connections")
        else:
            # If no edges, warn but don't error (user might be still building)
            warnings.append("No connections found. Connect components before executing workflow.")
        
        # Check for LLM Engine
        if "llmEngine" not in node_types:
            warnings.append("No LLM Engine node found. Workflow may not generate responses.")
        
        is_valid = len(errors) == 0
        
        return {
            "valid": is_valid,
            "errors": errors,
            "warnings": warnings
        }
    
    async def execute_workflow(
        self,
        workflow_id: int,
        query: str,
        session_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """Execute a workflow with a user query."""
        workflow = self.get_workflow(workflow_id)
        if not workflow:
            raise ValueError(f"Workflow {workflow_id} not found")
        
        # Validate workflow
        validation = self.validate_workflow(workflow.nodes, workflow.edges)
        if not validation["valid"]:
            raise ValueError(f"Invalid workflow: {', '.join(validation['errors'])}")
        
        # Create or get chat session
        if not session_id:
            session = ChatSession(
                workflow_id=workflow_id,
                session_name=f"Session for {workflow.name}"
            )
            self.db.add(session)
            self.db.commit()
            self.db.refresh(session)
            session_id = session.id
        else:
            session = self.db.query(ChatSession).filter(ChatSession.id == session_id).first()
        
        # Save user message
        user_message = ChatMessage(
            session_id=session_id,
            role="user",
            content=query
        )
        self.db.add(user_message)
        self.db.commit()
        
        # Build execution graph
        node_map = {node["id"]: node for node in workflow.nodes}
        edge_map = {}
        for edge in workflow.edges:
            source = edge["source"]
            if source not in edge_map:
                edge_map[source] = []
            edge_map[source].append(edge["target"])
        
        # Execute workflow components in order
        context = ""
        current_nodes = [n for n in workflow.nodes if n.get("type") == "userQuery"]
        result = query
        
        # Track visited nodes to avoid cycles
        visited = set()
        
        while current_nodes:
            next_nodes = []
            
            for node in current_nodes:
                node_id = node["id"]
                if node_id in visited:
                    continue
                visited.add(node_id)
                
                node_type = node.get("type")
                node_data = node.get("data", {})
                
                if node_type == "userQuery":
                    # User query component - just pass through
                    result = query
                
                elif node_type == "knowledgeBase":
                    # Knowledge base component - retrieve context
                    if result:  # Use current result as query
                        search_results = self.document_service.search_documents(
                            query=result,
                            top_k=node_data.get("top_k", 5),
                            embedding_model=node_data.get("embedding_model", "openai")
                        )
                        
                        # Format context from search results
                        if search_results:
                            context_parts = []
                            for r in search_results:
                                context_parts.append(r.get("text", ""))
                            context = "\n\n".join(context_parts)
                        else:
                            context = ""
                
                elif node_type == "llmEngine":
                    # LLM Engine component
                    llm_model = node_data.get("llm_model", "openai")
                    model_name = node_data.get("model_name", "gpt-3.5-turbo")
                    custom_prompt = node_data.get("prompt", "")
                    temperature = node_data.get("temperature", 0.7)
                    max_tokens = node_data.get("max_tokens", 1000)
                    
                    # Check if web search is enabled
                    use_web_search = node_data.get("use_web_search", False)
                    web_search_provider = node_data.get("web_search_provider", "serpapi")
                    
                    search_context = ""
                    if use_web_search:
                        try:
                            search_results = await self.web_search_service.search(
                                query=result,
                                provider=web_search_provider,
                                num_results=node_data.get("web_search_results", 5)
                            )
                            search_context = self.web_search_service.format_search_results_as_context(
                                search_results
                            )
                        except Exception as e:
                            # Web search failed, continue without it
                            pass
                    
                    # Combine contexts
                    final_context = ""
                    if context:
                        final_context += f"Document Context:\n{context}\n\n"
                    if search_context:
                        final_context += search_context
                    
                    # Generate response
                    result = await self.llm_service.generate_response(
                        query=result,
                        context=final_context if final_context else None,
                        prompt=custom_prompt if custom_prompt else None,
                        model=llm_model,
                        model_name=model_name,
                        temperature=temperature,
                        max_tokens=max_tokens
                    )
                
                elif node_type == "output":
                    # Output component - final result
                    # Result is already set from previous component
                    pass
                
                # Get next nodes
                if node_id in edge_map:
                    for target_id in edge_map[node_id]:
                        if target_id not in visited:
                            next_nodes.append(node_map[target_id])
            
            current_nodes = next_nodes
        
        # Save assistant message
        assistant_message = ChatMessage(
            session_id=session_id,
            role="assistant",
            content=result,
            meta_data={"context_used": bool(context)}
        )
        self.db.add(assistant_message)
        self.db.commit()
        
        return {
            "response": result,
            "session_id": session_id,
            "context_used": bool(context)
        }
    
    def create_chat_session(self, workflow_id: int, session_name: Optional[str] = None) -> ChatSession:
        """Create a new chat session."""
        session = ChatSession(
            workflow_id=workflow_id,
            session_name=session_name or f"Chat Session"
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session
    
    def get_chat_messages(self, session_id: int) -> List[ChatMessage]:
        """Get all messages for a chat session."""
        return self.db.query(ChatMessage).filter(
            ChatMessage.session_id == session_id
        ).order_by(ChatMessage.created_at).all()
    
    def get_chat_sessions(self, workflow_id: int) -> List[ChatSession]:
        """Get all chat sessions for a workflow."""
        return self.db.query(ChatSession).filter(
            ChatSession.workflow_id == workflow_id
        ).order_by(ChatSession.created_at.desc()).all()

