"""Department endpoints (Spring: @RestController + @RequestMapping("/department"))."""
from fastapi import APIRouter

from app.core.database import SessionDep
from app.schemas.common import ApiResponse
from app.schemas.department import DepartmentRequest, DepartmentResponse, DepartmentWithUsersResponse
from app.services import department_service

router = APIRouter(prefix="/department", tags=["Departments"])


@router.post("", status_code=201)  # POST /department
async def create_department(department: DepartmentRequest, session: SessionDep) -> ApiResponse[DepartmentResponse]:
    created = department_service.create_department(session, department)
    return ApiResponse.ok(DepartmentResponse.model_validate(created), "Department created")


@router.get("/{department_id}")  # GET /department/{department_id}
async def get_department(department_id: int, session: SessionDep) -> ApiResponse[DepartmentWithUsersResponse]:
    department = department_service.get_department(session, department_id)
    # model_validate reads department.users -> lazy SELECT * FROM user WHERE department_id = ?
    # each user is turned into a UserSummary (no department inside, so no loop)
    return ApiResponse.ok(DepartmentWithUsersResponse.model_validate(department), "Department retrieved")
