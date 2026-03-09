from fastapi import Depends, HTTPException, status
from app.models.user import User, UserRole
from app.core.auth.dependencies import get_current_user

def require_role(*roles: UserRole):
    """
      Returns a dependency that checks if current user has one of the required roles.

      Usage in route:
          Depends(require_role(UserRole.manager, UserRole.superuser))
      """

    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Access denied. Required roles: {[r.value for r in roles]}"
            )
        return current_user
    return role_checker

def require_admin():
    return require_role(UserRole.admin, UserRole.superuser)

def require_superuser():
    return require_role(UserRole.superuser)