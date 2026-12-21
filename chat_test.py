from app.assistant import new_chat, chat

s = new_chat()
print(chat(s, "What defect is this?", "data/samples/scratches_241.jpg"))
print("\n---\n")
print(chat(s, "And how serious is it for a steel sheet?"))
print("\n---\n")
print(chat(s, "Check this one too.", "data/samples/inclusion_241.jpg"))