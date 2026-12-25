
from fastapi import WebSocket


class ConnectionManager:

    def __init__(self):
        # Store active WebSocket connections for each user
        self.active_connections: dict[int, list[WebSocket]] = {}

    # Connect a user to the WebSocket
    async def connect(self, websocket: WebSocket, user_id: int):

        await websocket.accept()

        if user_id not in self.active_connections:
            self.active_connections[user_id] = []

        self.active_connections[user_id].append(websocket)

    # Disconnect a user from the WebSocket
    def disconnect(self, websocket: WebSocket, user_id: int):

        if user_id in self.active_connections:

            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)

            # Remove user entry if no connections remain
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

    # Send a notification to a specific user
    async def send_personal_message(
        self,
        message: dict,
        user_id: int
    ):

        connections = self.active_connections.get(user_id, [])

        for connection in connections.copy():

            try:
                await connection.send_json(message)

            except Exception:
                self.disconnect(connection, user_id)


# Create a shared connection manager
manager = ConnectionManager()
