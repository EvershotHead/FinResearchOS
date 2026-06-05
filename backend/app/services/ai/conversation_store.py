"""Conversation Store - persist conversations, messages, and tool calls."""
import json
import os
import uuid
from datetime import datetime
from typing import Any


class ConversationStore:
    """Store for conversations, messages, and tool calls using JSON files."""

    def __init__(self, store_dir: str = None):
        if store_dir is None:
            store_dir = os.path.join(
                os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                "data", "copilot"
            )
        self.store_dir = store_dir
        self._ensure_dir()

    def _ensure_dir(self):
        """Ensure store directory exists."""
        os.makedirs(self.store_dir, exist_ok=True)

    def _conversation_path(self, conversation_id: str) -> str:
        """Get path to conversation file."""
        return os.path.join(self.store_dir, f"{conversation_id}.json")

    def create_conversation(self, title: str = "New Conversation") -> dict:
        """Create a new conversation.

        Args:
            title: Conversation title.

        Returns:
            Conversation dict.
        """
        conversation_id = f"conv_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
        now = datetime.now().isoformat()

        conversation = {
            "conversation_id": conversation_id,
            "title": title,
            "created_at": now,
            "updated_at": now,
            "messages": [],
            "tool_calls": [],
        }

        # Save to file
        with open(self._conversation_path(conversation_id), "w", encoding="utf-8") as f:
            json.dump(conversation, f, ensure_ascii=False, indent=2)

        return conversation

    def get_conversation(self, conversation_id: str) -> dict | None:
        """Get a conversation by ID.

        Args:
            conversation_id: Conversation ID.

        Returns:
            Conversation dict or None if not found.
        """
        path = self._conversation_path(conversation_id)
        if not os.path.exists(path):
            return None

        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return None

    def list_conversations(self) -> list[dict]:
        """List all conversations.

        Returns:
            List of conversation summaries.
        """
        conversations = []
        for filename in os.listdir(self.store_dir):
            if filename.endswith(".json"):
                filepath = os.path.join(self.store_dir, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        conv = json.load(f)
                    conversations.append({
                        "conversation_id": conv.get("conversation_id", ""),
                        "title": conv.get("title", ""),
                        "created_at": conv.get("created_at", ""),
                        "updated_at": conv.get("updated_at", ""),
                        "last_message_preview": self._get_last_message_preview(conv),
                        "message_count": len(conv.get("messages", [])),
                    })
                except Exception:
                    continue

        # Sort by updated_at descending
        conversations.sort(key=lambda x: x.get("updated_at", ""), reverse=True)
        return conversations

    def add_message(self, conversation_id: str, role: str, content: str,
                    provider: str = None, model: str = None,
                    tool_calls: list = None, citations: list = None) -> dict:
        """Add a message to a conversation.

        Args:
            conversation_id: Conversation ID.
            role: Message role (user, assistant, tool, system).
            content: Message content.
            provider: LLM provider name.
            model: LLM model name.
            tool_calls: Tool calls in the message.
            citations: Citations in the message.

        Returns:
            Message dict.
        """
        conv = self.get_conversation(conversation_id)
        if not conv:
            raise ValueError(f"Conversation not found: {conversation_id}")

        message_id = f"msg_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
        now = datetime.now().isoformat()

        message = {
            "message_id": message_id,
            "conversation_id": conversation_id,
            "role": role,
            "content": content,
            "provider": provider,
            "model": model,
            "tool_calls": tool_calls or [],
            "citations": citations or [],
            "created_at": now,
        }

        conv["messages"].append(message)
        conv["updated_at"] = now

        # Save
        with open(self._conversation_path(conversation_id), "w", encoding="utf-8") as f:
            json.dump(conv, f, ensure_ascii=False, indent=2)

        return message

    def add_tool_call(self, conversation_id: str, message_id: str,
                      tool_name: str, tool_input: dict,
                      tool_output_summary: dict, status: str,
                      latency_ms: int = None, error_message: str = None) -> dict:
        """Add a tool call record.

        Args:
            conversation_id: Conversation ID.
            message_id: Associated message ID.
            tool_name: Tool name.
            tool_input: Tool input parameters.
            tool_output_summary: Summary of tool output.
            status: Tool call status (success, error).
            latency_ms: Latency in milliseconds.
            error_message: Error message if failed.

        Returns:
            Tool call dict.
        """
        conv = self.get_conversation(conversation_id)
        if not conv:
            raise ValueError(f"Conversation not found: {conversation_id}")

        tool_call_id = f"tc_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uuid.uuid4().hex[:6]}"
        now = datetime.now().isoformat()

        tool_call = {
            "tool_call_id": tool_call_id,
            "conversation_id": conversation_id,
            "message_id": message_id,
            "tool_name": tool_name,
            "tool_input_json": tool_input,
            "tool_output_summary_json": tool_output_summary,
            "status": status,
            "latency_ms": latency_ms,
            "created_at": now,
            "error_message": error_message,
        }

        conv["tool_calls"].append(tool_call)

        # Save
        with open(self._conversation_path(conversation_id), "w", encoding="utf-8") as f:
            json.dump(conv, f, ensure_ascii=False, indent=2)

        return tool_call

    def get_messages(self, conversation_id: str, limit: int = 50) -> list[dict]:
        """Get messages from a conversation.

        Args:
            conversation_id: Conversation ID.
            limit: Maximum number of messages to return.

        Returns:
            List of message dicts.
        """
        conv = self.get_conversation(conversation_id)
        if not conv:
            return []

        messages = conv.get("messages", [])
        return messages[-limit:]

    def get_tool_calls(self, conversation_id: str) -> list[dict]:
        """Get tool calls from a conversation.

        Args:
            conversation_id: Conversation ID.

        Returns:
            List of tool call dicts.
        """
        conv = self.get_conversation(conversation_id)
        if not conv:
            return []

        return conv.get("tool_calls", [])

    def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation.

        Args:
            conversation_id: Conversation ID.

        Returns:
            True if deleted, False if not found.
        """
        path = self._conversation_path(conversation_id)
        if os.path.exists(path):
            os.remove(path)
            return True
        return False

    def rename_conversation(self, conversation_id: str, new_title: str) -> bool:
        """Rename a conversation.

        Args:
            conversation_id: Conversation ID.
            new_title: New title.

        Returns:
            True if renamed, False if not found.
        """
        conv = self.get_conversation(conversation_id)
        if not conv:
            return False

        conv["title"] = new_title
        conv["updated_at"] = datetime.now().isoformat()

        with open(self._conversation_path(conversation_id), "w", encoding="utf-8") as f:
            json.dump(conv, f, ensure_ascii=False, indent=2)

        return True

    def _get_last_message_preview(self, conv: dict) -> str:
        """Get preview of last message."""
        messages = conv.get("messages", [])
        if not messages:
            return ""

        last_msg = messages[-1]
        content = last_msg.get("content", "")
        if len(content) > 100:
            return content[:100] + "..."
        return content
