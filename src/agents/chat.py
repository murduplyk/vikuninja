import argparse
import asyncio
import uuid

from google.adk.runners import InMemoryRunner
from google.genai import types

from src.agents.agent import root_agent


def _get_text(content: types.Content | None) -> str:
    if not content or not content.parts:
        return ""
    texts: list[str] = []
    for part in content.parts:
        if part.text:
            texts.append(part.text)
    return "\n".join(texts).strip()


async def run_chat(user_id: str, session_id: str, app_name: str) -> None:
    runner = InMemoryRunner(agent=root_agent, app_name=app_name)
    await runner.session_service.create_session(
        app_name=app_name,
        user_id=user_id,
        session_id=session_id,
    )

    print(f"Agent: {root_agent.name}")
    print(f"Session: {session_id}")
    print("Type /exit to quit.\n")

    async with runner:
        while True:
            user_text = input("you> ").strip()
            if not user_text:
                continue
            if user_text in {"/exit", "exit", "quit"}:
                break

            message = types.Content(role="user", parts=[types.Part(text=user_text)])
            final_text = ""
            async for event in runner.run_async(
                user_id=user_id,
                session_id=session_id,
                new_message=message,
            ):
                if event.author == root_agent.name and event.is_final_response():
                    candidate = _get_text(event.content)
                    if candidate:
                        final_text = candidate

            print(f"agent> {final_text or '[No text response]'}\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a local chat loop for the Vikuninja ADK agent.")
    parser.add_argument("--user-id", default="local-user")
    parser.add_argument("--session-id", default=f"local-{uuid.uuid4().hex[:8]}")
    parser.add_argument("--app-name", default="vikuninja-agent")
    args = parser.parse_args()
    asyncio.run(run_chat(user_id=args.user_id, session_id=args.session_id, app_name=args.app_name))


if __name__ == "__main__":
    main()
