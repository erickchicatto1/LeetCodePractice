import anthropic

client = anthropic.Anthropic()

message = client.messages.create(
    model="claude-sonnet-4-5",
    max_tokens=300,
    messages=[
        {"role": "user", "content": "Explícame en 3 líneas qué hace un bucle for en Python."}
    ],
)

print(message.content[0].text)
