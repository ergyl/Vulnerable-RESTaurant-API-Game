from apis.admin.schemas import DiskUsage
from apis.admin.utils import get_disk_usage
from apis.auth.utils import get_current_user
from db.models import User, UserRole
from db.session import get_db
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing_extensions import Annotated

router = APIRouter()


@router.get(
    "/admin/stats/disk", response_model=DiskUsage, status_code=status.HTTP_200_OK
)
def get_disk_usage_stats(
    current_user: Annotated[User, Depends(get_current_user)],
    parameters: str = "",
    db: Session = Depends(get_db),
):
    if current_user.role != UserRole.CHEF.value:
        raise HTTPException(
            status_code=403,
            detail="Only Chef is authorized to get current disk stats!"
        )

    _ALLOWED_DF_FLAGS = {
        "-a", "-h", "-H", "-i", "-k", "-l", "-P", "-T",
        "--all", "--human-readable", "--inodes",
        "--local", "--portability", "--total",
    }

    import shlex

    # ✅ validate BEFORE calling utility
    for param in shlex.split(parameters):
        if param not in _ALLOWED_DF_FLAGS:
            raise HTTPException(
                status_code=400,
                detail="Invalid df parameter"
            )

    try:
        usage = get_disk_usage(parameters)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid df parameter"
        )

    return DiskUsage(output=usage)
