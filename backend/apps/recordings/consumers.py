from channels.generic.websocket import AsyncJsonWebsocketConsumer


class MeetingProcessingConsumer(AsyncJsonWebsocketConsumer):
    """Pushes real-time transcription, diarization, and AI pipeline status updates."""

    async def connect(self):
        user = self.scope.get("user")
        if not user or not user.is_authenticated:
            await self.close(code=4001)
            return
        self.meeting_id = self.scope["url_route"]["kwargs"]["meeting_id"]
        self.group_name = f"meeting_processing_{self.meeting_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "group_name"):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def processing_update(self, event):
        await self.send_json(event["payload"])
