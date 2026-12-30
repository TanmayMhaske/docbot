import ollama

question = input("Ask me something: ")

response = ollama.chat(
    model="llama3.2:3b",
    messages=[{"role": "user", "content": question}],
)

print(response["message"]["content"])