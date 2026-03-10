# # from chat.chat_engine import chat

# # print("\nHealthcare AI Chat (type 'exit' to quit)\n")

# # while True:
# #     user_input = input("You: ").strip()

# #     if user_input.lower() in ["exit", "quit"]:
# #         break

# #     response = chat(user_input)
# #     print("\nAI:", response, "\n")
# from chat.chat_engine import chat

# print("\nHealthcare AI Chat")
# print("Ask questions using patient / encounter / claim IDs")
# print("Type 'exit' to quit\n")

# while True:
#     user_input = input("You: ").strip()

#     if user_input.lower() in ["exit", "quit"]:
#         print("Goodbye 👋")
#         break

#     response = chat(user_input)
#     print("\nAI:", response, "\n")


from chat.chat_engine import chat

print("\nHealthcare AI Chat (grounded)")
print("Type 'exit' to quit\n")

while True:
    q = input("You: ").strip()
    if q.lower() in ["exit", "quit"]:
        break
    print("\nAI:", chat(q), "\n")
