import json
import logging

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncWebsocketConsumer
from django.contrib.auth.models import User
from django.core.exceptions import ObjectDoesNotExist

from .models import Message, ChatSession

logger = logging.getLogger(__name__)


class ChatConsumer(AsyncWebsocketConsumer):
    async def connect(self):
        if not self.scope["user"].is_authenticated:
            await self.close()
            return

        self.username = self.scope["url_route"]["kwargs"]["username"]
        self.current_user = self.scope["user"].username

        # Validate that the requested chat is between two users who share a ChatSession
        try:
            other = await self._get_user_by_username(self.username)
        except Exception:
            logger.error(f"User {self.username} not found")
            await self.close()
            return

        allowed = await self._chat_session_exists(self.scope["user"], other)
        if not allowed:
            logger.error(f"ChatSession doesn't exist between {self.current_user} and {self.username}")
            await self.close()
            return

        users = sorted([self.username, self.scope["user"].username])
        self.room_group_name = f"chat_{users[0]}_{users[1]}"

        logger.info(f"✅ {self.current_user} connecting to group: {self.room_group_name}")
        await self.channel_layer.group_add(self.room_group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if hasattr(self, "room_group_name"):
            await self.channel_layer.group_discard(self.room_group_name, self.channel_name)

    async def receive(self, text_data):
        data = json.loads(text_data)
        message = data["message"]

        sender = self.scope["user"]
        try:
            receiver = await self._get_user_by_username(self.username)
        except ObjectDoesNotExist:
            logger.error(f"Receiver {self.username} not found")
            await self.close()
            return
        
        logger.info(f"📤 {sender.username} sending to {self.username}: {message[:50]}")
        await self._create_message(sender, receiver, message)

        logger.info(f"📢 Broadcasting to group: {self.room_group_name}")
        await self.channel_layer.group_send(
            self.room_group_name,
            {
                "type": "chat_message",
                "message": message,
                "sender": sender.username,
                "sender_channel_name": self.channel_name,  # Exclude sender from receiving echo
            },
        )

    async def chat_message(self, event):
        # Don't send the message back to the sender (they already have optimistic update)
        if event.get("sender_channel_name") == self.channel_name:
            logger.info(f"⏭️ Skipping echo for sender {event['sender']}")
            return
        
        logger.info(f"📨 {self.current_user} receiving message from {event['sender']}")
        await self.send(
            text_data=json.dumps({
                "message": event["message"],
                "sender": event["sender"],
            })
        )

    @database_sync_to_async
    def _get_user_by_username(self, username):
        return User.objects.get(username=username)


    @database_sync_to_async
    def _chat_session_exists(self, user_a, user_b):
        return ChatSession.objects.filter(participants=user_a).filter(participants=user_b).exists()

    @database_sync_to_async
    def _create_message(self, sender, receiver, message):
        Message.objects.create(sender=sender, receiver=receiver, message=message)
