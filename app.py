
import streamlit as st
import datetime
import re
import ast
import operator
from pypdf import PdfReader
from io import BytesIO

# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Jeeva's Personal AI Agent",
    page_icon="🤖",
    layout="centered"
)

st.title("🤖 Jeeva's Personal AI Agent")
st.write("Welcome! I am your Personal AI Assistant.")

# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "document_text" not in st.session_state:
    st.session_state.document_text = ""

if "uploaded_name" not in st.session_state:
    st.session_state.uploaded_name = ""

if "user_name" not in st.session_state:
    st.session_state.user_name = "Jeeva"

# ==========================================
# SIDEBAR
# ==========================================

st.sidebar.title("⚙️ AI Agent Settings")
st.sidebar.header("📂 Upload Document")

uploaded_file = st.sidebar.file_uploader(
    "Upload PDF or TXT",
    type=["pdf", "txt"]
)

# ==========================================
# DOCUMENT READING
# ==========================================

if uploaded_file is not None:

    if st.session_state.uploaded_name != uploaded_file.name:

        try:
            file_bytes = uploaded_file.getvalue()

            if uploaded_file.name.lower().endswith(".pdf"):

                reader = PdfReader(BytesIO(file_bytes))

                text = ""

                for page in reader.pages:
                    text += (page.extract_text() or "") + "\n"

            else:
                text = file_bytes.decode(
                    "utf-8",
                    errors="ignore"
                )

            st.session_state.document_text = text
            st.session_state.uploaded_name = uploaded_file.name

            if text.strip():
                st.sidebar.success("Document uploaded successfully!")
            else:
                st.sidebar.warning(
                    "No readable text found in this document."
                )

        except Exception as e:
            st.sidebar.error(f"File Error: {e}")

# ==========================================
# DOCUMENT STATUS
# ==========================================

if st.session_state.document_text:

    st.sidebar.success("Document Ready")

    st.sidebar.write(
        "File:",
        st.session_state.uploaded_name
    )

    st.sidebar.write(
        "Characters:",
        len(st.session_state.document_text)
    )

# ==========================================
# DOCUMENT SUMMARIZATION
# ==========================================

def summarize_document(text):

    sentences = re.split(
        r'(?<=[.!?])\s+',
        text
    )

    sentences = [
        sentence.strip()
        for sentence in sentences
        if len(sentence.strip()) > 20
    ]

    if not sentences:
        return "No readable content found in the document."

    summary = sentences[:10]

    return "\n".join(
        f"{i+1}. {sentence}"
        for i, sentence in enumerate(summary)
    )

# ==========================================
# DOCUMENT QUESTION ANSWERING
# ==========================================

def find_answer(question, document):

    if not document.strip():
        return "Please upload a PDF or TXT file first."

    q = question.lower().strip()

    patterns = {

        "student name": [
            r"student\s*name\s*[:\-]\s*(.+)",
            r"name\s*[:\-]\s*(.+)"
        ],

        "course": [
            r"course\s*name\s*[:\-]\s*(.+)",
            r"course\s*[:\-]\s*(.+)"
        ],

        "register number": [
            r"register\s*number\s*[:\-]\s*(.+)",
            r"registration\s*number\s*[:\-]\s*(.+)",
            r"reg\s*no\s*[:\-]\s*(.+)"
        ],

        "college": [
            r"college\s*name\s*[:\-]\s*(.+)",
            r"college\s*[:\-]\s*(.+)"
        ],

        "email": [
            r"email\s*[:\-]\s*(.+)"
        ],

        "phone": [
            r"phone\s*number\s*[:\-]\s*(.+)",
            r"mobile\s*number\s*[:\-]\s*(.+)"
        ]
    }

    for key, regex_list in patterns.items():

        if key in q or (
            key == "student name" and q == "name"
        ) or (
            key == "register number" and "register" in q
        ):

            for pattern in regex_list:

                match = re.search(
                    pattern,
                    document,
                    re.IGNORECASE | re.MULTILINE
                )

                if match:
                    return match.group(1).strip()

            return f"{key.title()} not found in the document."

    words = [
        word
        for word in re.findall(r'\w+', q)
        if len(word) > 2
    ]

    lines = document.splitlines()

    results = []

    for line in lines:

        line = line.strip()

        if not line:
            continue

        if any(word in line.lower() for word in words):

            if line not in results:
                results.append(line)

    if results:
        return (
            "Relevant information from your document:\n\n"
            + "\n".join(results[:8])
        )

    return "I couldn't find relevant information in the uploaded document."

# ==========================================
# SAFE CALCULATOR
# ==========================================

def calculate(expression):

    if not re.fullmatch(
        r'[0-9+\-*/().\s%]+',
        expression
    ):
        return "Invalid calculation."

    operators = {
        ast.Add: operator.add,
        ast.Sub: operator.sub,
        ast.Mult: operator.mul,
        ast.Div: operator.truediv,
        ast.Mod: operator.mod,
        ast.Pow: operator.pow,
        ast.UAdd: operator.pos,
        ast.USub: operator.neg
    }

    def evaluate(node):

        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if type(node.value) in (int, float):
                return node.value
            raise ValueError("Invalid number")

        if isinstance(node, ast.BinOp):
            op_type = type(node.op)

            if op_type not in operators:
                raise ValueError("Invalid operator")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if op_type is ast.Pow and abs(right) > 100:
                raise ValueError("Exponent too large")

            return operators[op_type](left, right)

        if isinstance(node, ast.UnaryOp):
            op_type = type(node.op)

            if op_type not in operators:
                raise ValueError("Invalid operator")

            return operators[op_type](evaluate(node.operand))

        raise ValueError("Invalid expression")

    try:
        expression = expression.replace("%", "/100")

        tree = ast.parse(expression, mode="eval")
        result = evaluate(tree)

        if isinstance(result, float):
            result = round(result, 8)

        return f"Answer: {result}"

    except ZeroDivisionError:
        return "Cannot divide by zero!"

    except Exception:
        return "Invalid calculation."

# ==========================================
# AI RESPONSE ENGINE
# ==========================================

def get_response(user_input):

    msg = user_input.lower().strip()

    # NAME MEMORY

    if msg.startswith("my name is "):

        name = user_input[11:].strip()

        if name:

            st.session_state.user_name = name.title()

            return (
                f"Nice to meet you, "
                f"{st.session_state.user_name}! "
                "I will remember your name during this session."
            )

        return "Please enter your name."

    elif msg in [
        "what is my name",
        "what's my name",
        "who am i",
        "my name"
    ]:

        return (
            f"Your name is "
            f"{st.session_state.user_name}."
        )

    # EXIT

    elif msg in ["exit", "quit", "bye"]:

        return "Goodbye! See you again!"

    # GREETING

    elif msg in ["hello", "hi", "hey", "hai"]:

        return (
            f"Hello {st.session_state.user_name}! "
            "Welcome back. How can I help you?"
        )

    # ABOUT AI

    elif "your name" in msg:

        return "I am Jeeva's Personal AI Assistant."

    elif "who created you" in msg:

        return (
            "I was created by Jeeva using "
            "Python and Streamlit."
        )

    # GEN AI

    elif "gen ai" in msg or "generative ai" in msg:

        return (
            "Generative AI is a technology that creates "
            "new content such as text, images, audio and code."
        )

    # PYTHON

    elif "python" in msg:

        return (
            "Python is a popular programming language used in "
            "Artificial Intelligence, Machine Learning, "
            "automation and web development."
        )

    # SQL

    elif "sql" in msg:

        return (
            "SQL stands for Structured Query Language. "
            "It is used to store, manage and retrieve "
            "database information."
        )

    # MACHINE LEARNING

    elif "machine learning" in msg:

        return (
            "Machine Learning is a branch of AI that allows "
            "computers to learn patterns from data."
        )

    # RAG

    elif "rag" in msg:

        return (
            "RAG means Retrieval Augmented Generation. "
            "It retrieves relevant information from documents "
            "and uses that information to generate answers."
        )

    # DATE

    elif "date" in msg and "update" not in msg:

        return datetime.datetime.now().strftime(
            "%d-%m-%Y"
        )

    # TIME

    elif "time" in msg:

        return datetime.datetime.now().strftime(
            "%I:%M:%S %p"
        )

    # DOCUMENT SUMMARY

    elif (
        msg.startswith("summarize")
        or msg.startswith("summarise")
    ):

        if st.session_state.document_text:

            return summarize_document(
                st.session_state.document_text
            )

        return "Please upload a PDF or TXT file first."

    # DOCUMENT QUESTIONS

    elif msg.startswith("ask:") or msg.startswith("ask "):

        question = re.sub(
            r"^ask\s*:?\s*",
            "",
            user_input,
            flags=re.IGNORECASE
        )

        return find_answer(
            question,
            st.session_state.document_text
        )

    # STUDENT DETAILS

    elif "student name" in msg or msg == "name":

        return find_answer(
            "student name",
            st.session_state.document_text
        )

    elif "course" in msg:

        return find_answer(
            "course",
            st.session_state.document_text
        )

    elif "register number" in msg or "registration number" in msg:

        return find_answer(
            "register number",
            st.session_state.document_text
        )

    elif "college" in msg:

        return find_answer(
            "college",
            st.session_state.document_text
        )

    elif "email" in msg:

        return find_answer(
            "email",
            st.session_state.document_text
        )

    elif "phone" in msg or "mobile" in msg:

        return find_answer(
            "phone",
            st.session_state.document_text
        )

    # CALCULATOR

    elif re.fullmatch(
        r'[0-9+\-*/().\s%]+',
        msg
    ):

        return calculate(msg)

    # HELP

    elif "help" in msg:

        return (
            "I can help you with:\n\n"
            "1. Hello\n"
            "2. Name Memory\n"
            "3. Gen AI\n"
            "4. Python\n"
            "5. SQL\n"
            "6. Machine Learning\n"
            "7. RAG\n"
            "8. Date and Time\n"
            "9. Calculations\n"
            "10. PDF Questions\n"
            "11. Document Summarization\n"
            "12. Student Details\n"
        )

    # UNKNOWN QUESTIONS

    else:

        return (
            "Sorry, I don't know that yet.\n\n"
            "Try:\n"
            "- hello\n"
            "- my name is Jeeva\n"
            "- what is my name\n"
            "- gen ai\n"
            "- python\n"
            "- sql\n"
            "- date\n"
            "- time\n"
            "- summarize\n"
            "- ask: student name\n"
            "- help"
        )

# ==========================================
# CHAT HISTORY
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

# ==========================================
# CHAT INPUT
# ==========================================

user_input = st.chat_input(
    "Ask Jeeva's AI Agent anything..."
)

if user_input:

    st.session_state.messages.append({
        "role": "user",
        "content": user_input
    })

    with st.chat_message("user"):

        st.markdown(user_input)

    response = get_response(user_input)

    st.session_state.messages.append({
        "role": "assistant",
        "content": response
    })

    with st.chat_message("assistant"):

        st.markdown(response)

# ==========================================
# SIDEBAR BUTTONS
# ==========================================

st.sidebar.divider()

if st.sidebar.button("🗑️ Clear Chat"):

    st.session_state.messages = []

    st.rerun()

if st.sidebar.button("📄 Clear Document"):

    st.session_state.document_text = ""
    st.session_state.uploaded_name = ""

    st.rerun()

st.sidebar.divider()

st.sidebar.caption(
    "Developed by Jeeva | Personal AI Agent"
)
