
from datetime import datetime
import json
from ddgs import DDGS

# Load saved memory
try:
    with open("memory.json", "r") as file:
        memory = json.load(file)
except FileNotFoundError:
    memory = {}

print("===== MY SMART AI AGENT =====")

while True:
    user = input("\nYou: ").lower().strip()

    if user == "hello":
        print("AI: Hello Jeeva!")

    elif user.startswith("my name is "):
        memory["name"] = user.replace("my name is ", "", 1)

        with open("memory.json", "w") as file:
            json.dump(memory, file)

        print("AI: I will remember your name!")

    elif user == "what is my name":
        print("AI:", memory.get("name", "I don't know yet"))

    elif user.startswith("my favourite colour is "):
        memory["colour"] = user.replace(
            "my favourite colour is ", "", 1
        )

        with open("memory.json", "w") as file:
            json.dump(memory, file)

        print("AI: I will remember your colour!")

    elif user == "what is my favourite colour":
        print("AI:", memory.get("colour", "I don't know yet"))

    elif user == "time":
        print("AI:", datetime.now().strftime("%I:%M:%S %p"))

    elif user == "date":
        print("AI:", datetime.now().strftime("%d-%m-%Y"))

    elif user.startswith(("add ", "subtract ", "multiply ", "divide ")):
        parts = user.split()

        if len(parts) != 3:
            print("AI: Example: add 5 3")
            continue

        operation = parts[0]

        try:
            num1 = float(parts[1])
            num2 = float(parts[2])

            if operation == "add":
                result = num1 + num2
            elif operation == "subtract":
                result = num1 - num2
            elif operation == "multiply":
                result = num1 * num2
            elif operation == "divide":
                if num2 == 0:
                    print("AI: Cannot divide by zero!")
                    continue
                result = num1 / num2

            print("AI:", result)

        except ValueError:
            print("AI: Please enter valid numbers.")

    elif user.startswith("search "):
        query = user.replace("search ", "", 1)

        try:
            print("AI: Searching the internet...")

            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=5))

                if not results:
                    print("AI: No results found.")
                else:
                    for result in results:
                        print("\nTitle:", result.get("title", ""))
                        print("Description:", result.get("body", ""))
                        print("Link:", result.get("href", ""))

        except Exception:
            print("AI: Search failed. Please try again.")

    elif user == "exit":
        print("AI: Goodbye!")
        break

    else:
        print("AI: I am still learning!")
