"""Department business logic (Spring: @Service). No HTTP here, see user_service.py."""
import logging

from sqlmodel import Session

from app.core.exceptions import NotFoundException
from app.models import Department
from app.schemas.department import DepartmentRequest

logger = logging.getLogger(__name__)


def get_department(session: Session, department_id: int) -> Department:
    department = session.get(Department, department_id)
    if department is None:
        logger.warning("Department id=%s not found", department_id)
        raise NotFoundException("Department", department_id)
    return department


def create_department(session: Session, data: DepartmentRequest) -> Department:
    department = Department.model_validate(data)
    session.add(department)
    session.commit()
    session.refresh(department)
    logger.info("Created department id=%s", department.id)
    return department
