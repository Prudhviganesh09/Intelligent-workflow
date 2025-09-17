from sqlalchemy.orm import Session
from typing import List, Optional
from models import Workflow, Component, Connection
from schemas import WorkflowCreate, ComponentCreate

class WorkflowService:
    def create_workflow(self, db: Session, workflow: WorkflowCreate) -> Workflow:
        db_workflow = Workflow(**workflow.dict())
        db.add(db_workflow)
        db.commit()
        db.refresh(db_workflow)
        return db_workflow

    def get_workflows(self, db: Session) -> List[Workflow]:
        return db.query(Workflow).filter(Workflow.is_active == True).all()

    def get_workflow(self, db: Session, workflow_id: int) -> Optional[Workflow]:
        return db.query(Workflow).filter(Workflow.id == workflow_id).first()

    def update_workflow(self, db: Session, workflow_id: int, workflow: WorkflowCreate) -> Optional[Workflow]:
        db_workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
        if db_workflow:
            for key, value in workflow.dict().items():
                setattr(db_workflow, key, value)
            db.commit()
            db.refresh(db_workflow)
        return db_workflow

    def delete_workflow(self, db: Session, workflow_id: int) -> bool:
        db_workflow = db.query(Workflow).filter(Workflow.id == workflow_id).first()
        if db_workflow:
            db_workflow.is_active = False
            db.commit()
            return True
        return False

    def create_component(self, db: Session, workflow_id: int, component: ComponentCreate) -> Component:
        db_component = Component(workflow_id=workflow_id, **component.dict())
        db.add(db_component)
        db.commit()
        db.refresh(db_component)
        return db_component

    def get_workflow_components(self, db: Session, workflow_id: int) -> List[Component]:
        return db.query(Component).filter(
            Component.workflow_id == workflow_id,
            Component.is_active == True
        ).all()

    def update_component(self, db: Session, component_id: int, component: ComponentCreate) -> Optional[Component]:
        db_component = db.query(Component).filter(Component.id == component_id).first()
        if db_component:
            for key, value in component.dict().items():
                setattr(db_component, key, value)
            db.commit()
            db.refresh(db_component)
        return db_component

    def delete_component(self, db: Session, component_id: int) -> bool:
        db_component = db.query(Component).filter(Component.id == component_id).first()
        if db_component:
            db_component.is_active = False
            db.commit()
            return True
        return False

    def create_connection(self, db: Session, workflow_id: int, connection: dict) -> Connection:
        db_connection = Connection(
            workflow_id=workflow_id,
            source_component_id=connection["source_component_id"],
            target_component_id=connection["target_component_id"]
        )
        db.add(db_connection)
        db.commit()
        db.refresh(db_connection)
        return db_connection

    def get_workflow_connections(self, db: Session, workflow_id: int) -> List[Connection]:
        return db.query(Connection).filter(Connection.workflow_id == workflow_id).all()

    def delete_connection(self, db: Session, connection_id: int) -> bool:
        connection = db.query(Connection).filter(Connection.id == connection_id).first()
        if connection:
            db.delete(connection)
            db.commit()
            return True
        return False

    def validate_workflow(self, db: Session, workflow_id: int) -> dict:
        """Validate that a workflow has the required components and connections"""
        components = self.get_workflow_components(db, workflow_id)
        connections = self.get_workflow_connections(db, workflow_id)
        
        # Check for required component types
        component_types = [comp.component_type for comp in components]
        required_types = ["user_query", "output"]
        
        missing_types = [t for t in required_types if t not in component_types]
        
        # Check for valid connections
        valid_connections = True
        for conn in connections:
            source_exists = any(comp.id == conn.source_component_id for comp in components)
            target_exists = any(comp.id == conn.target_component_id for comp in components)
            if not source_exists or not target_exists:
                valid_connections = False
                break
        
        return {
            "is_valid": len(missing_types) == 0 and valid_connections,
            "missing_components": missing_types,
            "valid_connections": valid_connections,
            "components": len(components),
            "connections": len(connections)
        }
