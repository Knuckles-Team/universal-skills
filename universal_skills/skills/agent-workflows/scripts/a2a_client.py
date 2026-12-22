#!/usr/bin/env python3
try:
    import httpx
except ImportError:
    print("Error: Missing required dependencies for the 'agent-workflows' skill.")
    print(
        "Please install them by running: pip install 'universal-skills[agent-workflows]'"
    )
    import sys

    sys.exit(1)

import asyncio
import json
import uuid
import argparse
import sys
import os
import re

from typing import Optional

# Seconds between two polls, and the longest wait for a task by default.
POLL_INTERVAL_S = 2.0
DEFAULT_MAX_WAIT_S = 600.0
PENDING_STATES = ("submitted", "running", "working")

# The caller's bearer token, or a file that holds it. There is no option for it: a
# command line is readable by other processes and stays in the shell history.
TOKEN_ENV = "A2A_BEARER_TOKEN"
TOKEN_FILE_ENV = "A2A_BEARER_TOKEN_FILE"
LOOPBACK_HOSTS = ("localhost", "127.0.0.1", "::1")


class TokenError(Exception):
    """The configured token cannot be used; the text never holds the token."""


class BearerAuth(httpx.Auth):
    """Signs each request; a token file is read again, so a renewed token is used."""

    def __init__(self, token="", path=""):
        self._token = token
        self._path = path

    def token(self):
        value = self._token
        if self._path:
            try:
                with open(self._path, encoding="utf-8") as f:
                    value = f.read()
            except (OSError, UnicodeDecodeError) as e:
                raise TokenError(
                    f"{TOKEN_FILE_ENV} cannot be read ({type(e).__name__})"
                ) from None
        value = value.strip()
        if not value or not value.isascii() or not value.isprintable() or " " in value:
            raise TokenError("The bearer token is empty or malformed")
        return value

    def auth_flow(self, request):
        request.headers["Authorization"] = f"Bearer {self.token()}"
        yield request


def bearer_auth(agent_url, insecure):
    """
    Returns the caller's credentials for the agent, or None without a token.

    A token goes only over verified TLS or to this machine.
    """
    token, path = os.environ.get(TOKEN_ENV, ""), os.environ.get(TOKEN_FILE_ENV, "")
    if not token and not path:
        return None
    if token and path:
        raise TokenError(f"Set {TOKEN_ENV} or {TOKEN_FILE_ENV}, not both")
    url = httpx.URL(agent_url)
    if url.host not in LOOPBACK_HOSTS and (url.scheme != "https" or insecure):
        raise TokenError("A bearer token needs https with certificate verification")
    auth = BearerAuth(token, path)
    auth.token()
    return auth


def parse_agents_md(agents_file_path: str, target_agent_name: str) -> Optional[str]:
    """
    Parses an AGENTS.md file to find the URL for a given agent name.
    Expects a markdown table format with 'Name' and 'Endpoint URL' columns.
    """
    if not os.path.exists(agents_file_path):
        print("Error: configured AGENTS file was not found")
        return None

    try:
        with open(agents_file_path, "r") as f:
            lines = f.readlines()

        # Very permissive parsing: Look for lines that look like table rows
        # with our target agent name and a URL.
        # This regex matches a markdown table row, looking for the name in the first column
        # and a URL in the second column.
        pattern = re.compile(
            rf"\|\s*{re.escape(target_agent_name)}\s*\|\s*(http[s]?://[^\s|]+)\s*\|",
            re.IGNORECASE,
        )

        for line in lines:
            match = pattern.search(line)
            if match:
                return match.group(1).strip()

        print("Error: configured agent was not found")
        return None

    except Exception as e:
        print(f"Error reading AGENTS file ({type(e).__name__})")
        return None


async def validate_agent_card(client, agent_url, print_card=False):
    """
    Validates the agent by fetching its well-known agent card.
    If print_card is True, fully outputs the card details.
    """
    card_url = f"{agent_url.rstrip('/')}/.well-known/agent-card.json"
    if print_card:
        print("Fetching the configured agent card.\n")
    try:
        resp = await client.get(card_url)
        if resp.status_code == 200:
            try:
                card_data = resp.json()
                if print_card:
                    print("--- Agent Card Details ---")
                    print(json.dumps(card_data, indent=2))
                return True
            except json.JSONDecodeError:
                print("Failed to decode agent card JSON")
                return False
        else:
            print(f"Failed to fetch agent card. Status Code: {resp.status_code}")
            return False
    except httpx.RequestError as e:
        print(f"Agent-card connection failed ({type(e).__name__})")
        return False


async def list_tasks(client, agent_url):
    """
    Fetches the queue of tasks from the backend.
    """
    print("Fetching the configured agent task queue.\n")
    payload = {
        "jsonrpc": "2.0",
        "method": "tasks/list",
        "params": {},
        "id": 1,
    }

    try:
        resp = await client.post(
            agent_url, json=payload, headers={"Content-Type": "application/json"}
        )

        if resp.status_code != 200:
            print(f"Error fetching tasks. Status Code: {resp.status_code}")
            print(f"Response body omitted (HTTP {resp.status_code}).")
            return

        data = resp.json()
        if "error" in data:
            if data["error"].get("code") == -32601:
                print("Error: The agent does not support the 'tasks/list' method.")
            else:
                print(f"JSON-RPC error code: {data['error'].get('code', 'unknown')}")
            return

        tasks = data.get("result", {}).get("tasks", [])
        if not tasks:
            print("No active tasks found in the queue.")
            return

        print("--- Task Queue ---")
        for task in tasks:
            t_id = task.get("id", "Unknown")
            state = task.get("status", {}).get("state", "Unknown")
            print(f"Task ID: {t_id} | State: {state}")

    except httpx.RequestError as e:
        print(f"Connection failed during tasks/list ({type(e).__name__})")
    except json.JSONDecodeError:
        print("Failed to decode tasks/list response JSON")


async def send_message(client, agent_url, message_text) -> Optional[str]:
    """
    Sends a message to the agent via JSON-RPC and returns the task id at once.

    The send does not wait for the reply: a run can outlive one request, and an
    agent may refuse a send that waits. The caller polls the task.
    """
    print("\nSending a message to the configured agent.")
    message_id = str(uuid.uuid4())

    payload = {
        "jsonrpc": "2.0",
        "method": "message/send",
        "params": {
            "message": {
                "kind": "message",
                "role": "user",
                "parts": [{"kind": "text", "text": message_text}],
                "messageId": message_id,
            },
            "configuration": {"blocking": False},
        },
        "id": 1,
    }

    try:
        resp = await client.post(
            agent_url,
            json=payload,
            headers={
                "Content-Type": "application/json",
                "Idempotency-Key": message_id,
            },
        )

        if resp.status_code != 200:
            print(f"Error sending message. Status Code: {resp.status_code}")
            print(f"Response body omitted (HTTP {resp.status_code}).")
            return None

        data = resp.json()
        if "error" in data:
            print(f"JSON-RPC error code: {data['error'].get('code', 'unknown')}")
            return None

        if "result" in data and "id" in data["result"]:
            task_id = data["result"]["id"]
            print("Task submitted.")
            return task_id
        else:
            print("Unexpected response format.")
            return None

    except httpx.RequestError as e:
        print(f"Connection failed during message send ({type(e).__name__})")
        return None
    except json.JSONDecodeError:
        print("Failed to decode message response JSON")
        return None


async def poll_task(client, agent_url, task_id, max_wait=DEFAULT_MAX_WAIT_S):
    """
    Polls the task status until the task ends, for at most ``max_wait`` seconds.
    """
    try:
        async with asyncio.timeout(max_wait):
            return await _poll_until_ended(client, agent_url, task_id)
    except TimeoutError:
        print(f"No result after {max_wait:g} seconds; the task may still be running.")
        print(f"Task ID: {task_id}")
        return None


async def _poll_until_ended(client, agent_url, task_id):
    print("Polling for the configured task result.")

    while True:
        await asyncio.sleep(POLL_INTERVAL_S)
        poll_payload = {
            "jsonrpc": "2.0",
            "method": "tasks/get",
            "params": {"id": task_id},
            "id": 2,
        }

        try:
            poll_resp = await client.post(
                agent_url,
                json=poll_payload,
                headers={"Content-Type": "application/json"},
            )

            if poll_resp.status_code != 200:
                print(f"Polling Failed: {poll_resp.status_code}")
                print("Polling response body omitted.")
                break

            poll_data = poll_resp.json()

            if "error" in poll_data:
                print(
                    f"Polling JSON-RPC error code: "
                    f"{poll_data['error'].get('code', 'unknown')}"
                )
                break

            if "result" in poll_data:
                status = poll_data["result"].get("status", {})
                state = status.get("state")
                print(f"Task State: {state}")

                if state not in PENDING_STATES:
                    print(f"\nTask Finished with state: {state}")
                    return poll_data["result"]
            else:
                print("Unexpected polling response format.")
                break

        except httpx.RequestError as e:
            print(f"Connection failed during polling ({type(e).__name__})")
            break
        except json.JSONDecodeError:
            print("Failed to decode polling response JSON")
            break


async def stream_task(client, agent_url, task_id, max_wait=DEFAULT_MAX_WAIT_S):
    """
    Follows the task's events (SSE) until it ends, then reads its result.

    Without a usable stream the client polls.
    """
    print("Streaming updates for the configured task.\n")
    try:
        async with asyncio.timeout(max_wait):
            await _follow_events(client, agent_url, task_id)
    except TimeoutError:
        print(f"The stream did not end within {max_wait:g} seconds.")
    except httpx.RequestError as e:
        print(f"Connection failed during streaming ({type(e).__name__})")

    print("\nFetching the final result...")
    return await poll_task(client, agent_url, task_id, max_wait)


async def _follow_events(client, agent_url, task_id):
    payload = {
        "jsonrpc": "2.0",
        "method": "tasks/resubscribe",
        "params": {"id": task_id},
        "id": 2,
    }
    headers = {"Content-Type": "application/json", "Accept": "text/event-stream"}
    async with client.stream(
        "POST", agent_url, json=payload, headers=headers
    ) as response:
        if response.status_code != 200:
            print(f"No stream (HTTP {response.status_code}); polling instead.")
            return
        async for line in response.aiter_lines():
            if not line.startswith("data:"):
                continue
            try:
                event = json.loads(line[5:]).get("result") or {}
            except json.JSONDecodeError:
                print("Stream event was not valid JSON; body omitted.")
                continue
            print(f"Event: {event.get('kind', 'update')}")
            if event.get("final"):
                return


def artifact_texts(result):
    """
    Returns the text parts of the task's artifacts, where an agent puts its output.
    """
    return [
        part["text"]
        for artifact in result.get("artifacts") or []
        for part in artifact.get("parts") or []
        if part.get("text")
    ]


def print_result(result):
    """
    Prints the final result from the agent.
    """
    if not result:
        return

    texts = artifact_texts(result)
    if texts:
        print("\n--- Agent Response ---")
        for text in texts:
            print(text)
        return

    history = result.get("history", [])
    if history:
        last_msg = None
        # Find the last message that is NOT from the user (i.e., the agent's response)
        for msg in reversed(history):
            if msg.get("role") != "user":
                last_msg = msg
                break

        if last_msg:
            print("\n--- Agent Response ---")
            if "parts" in last_msg:
                for part in last_msg["parts"]:
                    if "text" in part:
                        print(part["text"])
                    elif "content" in part:
                        print(part["content"])
            else:
                print(f"Final Message (No parts): {last_msg}")
        else:
            print("\n--- No Agent Response Found in History ---")


async def main():
    parser = argparse.ArgumentParser(
        description="A2A Client for communicating with other agents."
    )

    parser.add_argument(
        "--action",
        choices=["chat", "get-card", "list-tasks"],
        default="chat",
        help="The action to perform on the target agent (default: chat).",
    )
    # Make url optional, as we can now use agent-name
    parser.add_argument(
        "--url",
        required=False,
        help="The base URL of the A2A Agent (e.g., https://agent.example/a2a/). Use this OR --agent-name.",
    )
    parser.add_argument(
        "--agent-name",
        required=False,
        help="The name of the target agent to look up in AGENTS.md.",
    )
    parser.add_argument(
        "--agents-file",
        required=False,
        default="agent/AGENTS.md",
        help="Path to the AGENTS.md file (default: agent/AGENTS.md).",
    )
    parser.add_argument(
        "--query",
        required=False,
        help="The message/query to send to the agent (Required for 'chat' action).",
    )
    parser.add_argument(
        "--stream",
        action="store_true",
        help="Use Server-Sent Events (SSE) streaming instead of polling for task status.",
    )
    parser.add_argument(
        "--max-wait",
        type=float,
        default=DEFAULT_MAX_WAIT_S,
        help="Longest wait for the result in seconds (default: 600).",
    )
    parser.add_argument(
        "--insecure",
        action="store_true",
        help="Disable SSL certificate verification for httpx requests.",
    )

    args = parser.parse_args()

    if not args.url and not args.agent_name:
        parser.error("Either --url or --agent-name must be provided.")

    if args.action == "chat" and not args.query:
        parser.error("The --query argument is required when the action is 'chat'.")

    if args.url and args.agent_name:
        print("Warning: Both --url and --agent-name provided. Using --url.")
        agent_url = args.url
    elif args.url:
        agent_url = args.url
    else:
        print("Looking up the configured agent.")
        agent_url = parse_agents_md(args.agents_file, args.agent_name)
        if not agent_url:
            sys.exit(1)

    print("Initializing A2A Client...")
    print("Target agent configured.")
    print(f"Action: {args.action}")
    if args.insecure:
        print("Warning: SSL verification is disabled (--insecure)")

    # httpx config
    verify_ssl = not args.insecure

    try:
        auth = bearer_auth(agent_url, args.insecure)
    except TokenError as e:
        print(f"Error: {e}")
        sys.exit(1)

    async with httpx.AsyncClient(timeout=60.0, verify=verify_ssl, auth=auth) as client:
        if args.action == "get-card":
            await validate_agent_card(client, agent_url, print_card=True)
            sys.exit(0)

        elif args.action == "list-tasks":
            await list_tasks(client, agent_url)
            sys.exit(0)

        elif args.action == "chat":
            query = args.query
            print("Query configured.")

            # 1. Validate Agent (Silently)
            if not await validate_agent_card(client, agent_url, print_card=False):
                print("Agent validation failed. Aborting.")
                sys.exit(1)

            # 2. Send Message
            task_id = await send_message(client, agent_url, query)
            if not task_id:
                print("Failed to submit task. Aborting.")
                sys.exit(1)

            # 3. Stream or Poll for Result
            if args.stream:
                result = await stream_task(client, agent_url, task_id, args.max_wait)
            else:
                result = await poll_task(client, agent_url, task_id, args.max_wait)

            # 4. Print Result
            print_result(result)
            if result is None:
                sys.exit(1)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except TokenError as error:
        print(f"Error: {error}")
        sys.exit(1)
