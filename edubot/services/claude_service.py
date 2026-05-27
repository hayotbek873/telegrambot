from anthropic import AsyncAnthropic
from config import CLAUDE_API_KEY, CLAUDE_MODEL, CLAUDE_TIMEOUT

client = AsyncAnthropic(api_key=CLAUDE_API_KEY, timeout=CLAUDE_TIMEOUT)


async def claude_response(system_prompt: str, user_message: str, max_tokens: int = 4096) -> str:
    try:
        response = await client.messages.create(
            model=CLAUDE_MODEL,
            system=system_prompt,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": user_message}],
        )
        return response.content[0].text
    except Exception as e:
        raise Exception(f"Claude API xatosi: {str(e)}")


async def claude_response_with_history(
    system_prompt: str, messages: list, max_tokens: int = 4096
) -> str:
    try:
        response = await client.messages.create(
            model=CLAUDE_MODEL,
            system=system_prompt,
            max_tokens=max_tokens,
            messages=messages,
        )
        return response.content[0].text
    except Exception as e:
        raise Exception(f"Claude API xatosi: {str(e)}")
