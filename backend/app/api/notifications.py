
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from jose import jwt, JWTError
from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.config import settings
from app.models.user import User
from app.services.connection_manager import manager


router = APIRouter(tags=["Real-Time Notifications"])


@router.websocket("/ws/notifications")
async def websocket_notifications(websocket: WebSocket):

    # Receive JWT token from the WebSocket query parameters
    token = websocket.query_params.get("token")

    if not token:
        await websocket.close(code=1008)
        return

    db: Session = SessionLocal()
    user_id = None
    connected = False



    try:

        # Decode and validate the JWT token
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        user_id = payload.get("sub")

        if user_id is None:
            await websocket.close(code=1008)
            return

        user_id = int(user_id)

        # Find the authenticated user
        user = db.query(User).filter(
            User.id == user_id
        ).first()

        if not user or not user.is_active:
            await websocket.close(code=1008)
            return

        # Register the WebSocket connection
        await manager.connect(websocket, user.id)
        connected = True

        # Keep the connection alive
        while True:
            await websocket.receive_text()

    except (JWTError, ValueError, TypeError):
        await websocket.close(code=1008)

    except WebSocketDisconnect:
        pass
    finally:

     if connected and user_id is not None:
        manager.disconnect(websocket, user_id)

    db.close()