import tiktoken
from app.schemas.chat import ChatMessage

tokenizer = tiktoken.get_encoding("o200k_harmony")


def count_tokens(text: str) -> int:
    return len(tokenizer.encode_ordinary(text))

def trim_history(
    history: list[ChatMessage],
    available_tokens: int
) -> list[ChatMessage]:

    selected = []

    for message in reversed(history):

        cost = count_tokens(message.content) + 12

        if cost > available_tokens:
            break

        selected.append(message)
        available_tokens -= cost

    selected.reverse()
    
    while selected and selected[0].role == "assistant":
      selected.pop(0)

    return selected