
import datetime

print("===== MY AI AGENT =====")
print("Hello! I am your AI Assistant.")

while True:

    question = input("\nYou: ").lower().strip()

    if question == "hello":
        print("AI: Hello Jeeva!")

    elif question == "your name":
        print("AI: I am your Personal AI Assistant.")

    elif question == "gen ai":
        print("AI: Gen AI creates text, images and code.")

    elif question == "date":
        today = datetime.date.today()
        print("AI:", today.strftime("%d-%m-%Y"))

    elif question == "time":
        current_time = datetime.datetime.now()
        print("AI:", current_time.strftime("%I:%M %p"))

    elif question == "python":
        print("AI: Python is a popular programming language.")

    elif question.startswith("add "):
        try:
            numbers = question.split()
            result = float(numbers[1]) + float(numbers[2])
            print("AI: Answer =", result)
        except (ValueError, IndexError):
            print("AI: Please enter like add 10 20")

    elif question.startswith("subtract "):
        try:
            numbers = question.split()
            result = float(numbers[1]) - float(numbers[2])
            print("AI: Answer =", result)
        except (ValueError, IndexError):
            print("AI: Please enter like subtract 50 20")

    elif question.startswith("multiply "):
        try:
            numbers = question.split()
            result = float(numbers[1]) * float(numbers[2])
            print("AI: Answer =", result)
        except (ValueError, IndexError):
            print("AI: Please enter like multiply 5 5")

    elif question.startswith("divide "):
        try:
            numbers = question.split()
            num1 = float(numbers[1])
            num2 = float(numbers[2])

            if num2 == 0:
                print("AI: Cannot divide by zero!")
            else:
                result = num1 / num2
                print("AI: Answer =", result)

        except (ValueError, IndexError):
            print("AI: Please enter like divide 20 5")

    elif question == "exit":
        print("AI: Goodbye! See you again.")
        break

    else:
        print("AI: Sorry, I don't know that yet.")
