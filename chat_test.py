from app.assistant import new_chat, chat
s = new_chat()
print(chat(s, "Inspect the folder data/batch_demo for line_C and summarize."))
print("\n---\n")
print(chat(s, "How many batch inspections are logged and what share were uncertain?"))