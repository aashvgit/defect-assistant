from app.assistant import new_chat, chat

s = new_chat()
print(chat(s, "How many inspections are logged, broken down by defect type?"))
print("\n---\n")
print(chat(s, "Which production line has the most scratches, and what share of that line's defects is it?"))
print("\n---\n")
print(chat(s, "Inspect this one from line_B.", "data/samples/scratches_241.jpg"))
print("\n---\n")
print(chat(s, "How many live inspections have been logged so far?"))
