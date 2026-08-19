import tkinter as tk
from tkinter import messagebox
import math
import re
import speech_recognition as sr
import pyttsx3
import threading

from word2number import w2n


# =========================================================
# TEXT TO SPEECH
# =========================================================

engine = pyttsx3.init()
engine.setProperty("rate", 165)


def speak(text):
    print("Calculator:", text)

    def run_voice():
        try:
            engine.say(text)
            engine.runAndWait()
        except Exception as e:
            print("TTS Error:", e)

    threading.Thread(
        target=run_voice,
        daemon=True
    ).start()


# =========================================================
# SPEECH RECOGNITION
# =========================================================

recognizer = sr.Recognizer()


# =========================================================
# GLOBAL EXPRESSION
# =========================================================

expression = ""


# =========================================================
# DISPLAY
# =========================================================

def update_display(text):
    expression_var.set(text)


def show_result(result):
    if isinstance(result, float):

        if result.is_integer():
            result = int(result)

        else:
            result = round(result, 6)

    result_label.config(
        text=str(result)
    )

    expression_var.set(
        str(result)
    )

    return result


# =========================================================
# NUMBER WORD CONVERTER
# =========================================================

def convert_word_numbers(text):

    """
    Converts spoken number words to numbers.

    Example:
        three plus two
        -> 3 plus 2

        twenty five multiplied by four
        -> 25 multiplied by 4
    """

    text = text.lower()

    # First try to convert complete number phrases.
    # This handles:
    # one
    # twenty five
    # one hundred twenty five
    # etc.

    number_words = {
        "zero", "one", "two", "three", "four",
        "five", "six", "seven", "eight", "nine",
        "ten", "eleven", "twelve", "thirteen",
        "fourteen", "fifteen", "sixteen",
        "seventeen", "eighteen", "nineteen",
        "twenty", "thirty", "forty", "fifty",
        "sixty", "seventy", "eighty", "ninety",
        "hundred", "thousand", "million",
        "billion", "and"
    }

    words = text.split()

    result_words = []
    current_number_words = []

    for word in words:

        clean_word = re.sub(
            r"[^\w-]",
            "",
            word
        )

        if clean_word in number_words:

            current_number_words.append(
                clean_word
            )

        else:

            if current_number_words:

                number_text = " ".join(
                    current_number_words
                )

                try:

                    number = w2n.word_to_num(
                        number_text
                    )

                    result_words.append(
                        str(number)
                    )

                except Exception:

                    result_words.extend(
                        current_number_words
                    )

                current_number_words = []

            result_words.append(
                word
            )

    if current_number_words:

        number_text = " ".join(
            current_number_words
        )

        try:

            number = w2n.word_to_num(
                number_text
            )

            result_words.append(
                str(number)
            )

        except Exception:

            result_words.extend(
                current_number_words
            )

    return " ".join(result_words)


# =========================================================
# NORMALIZE VOICE COMMAND
# =========================================================

def normalize_voice_command(command):

    command = command.lower().strip()

    print("Original voice:", command)

    # -----------------------------------------------------
    # Convert spoken numbers
    # -----------------------------------------------------

    command = convert_word_numbers(
        command
    )

    # -----------------------------------------------------
    # Remove unnecessary words
    # -----------------------------------------------------

    command = command.replace(
        "is equal to",
        " "
    )

    command = command.replace(
        "equals",
        " "
    )

    command = command.replace(
        "equal to",
        " "
    )

    command = command.replace(
        "what is",
        " "
    )

    command = command.replace(
        "calculate",
        " "
    )

    command = command.replace(
        "calculate the",
        " "
    )

    command = command.replace(
        "please",
        " "
    )

    # -----------------------------------------------------
    # Operations
    # -----------------------------------------------------

    replacements = {

        "multiplied by": "*",
        "multiply by": "*",
        "multiply": "*",
        "times": "*",

        "divided by": "/",
        "divide by": "/",
        "divide": "/",

        "plus": "+",
        "add": "+",
        "added to": "+",

        "minus": "-",
        "subtract": "-",
        "subtracted from": "-",

        "modulus": "%",
        "modulo": "%",
        "remainder": "%",

        "raised to the power of": "**",
        "raised to": "**",
        "power of": "**",
        "power": "**"
    }

    # Longer phrases first
    for phrase in sorted(
        replacements,
        key=len,
        reverse=True
    ):

        command = command.replace(
            phrase,
            replacements[phrase]
        )

    # -----------------------------------------------------
    # Symbols recognized by speech
    # -----------------------------------------------------

    command = command.replace(
        "×",
        "*"
    )

    command = command.replace(
        "÷",
        "/"
    )

    command = command.replace(
        "−",
        "-"
    )

    command = command.replace(
        "=", ""
    )

    # -----------------------------------------------------
    # Remove extra spaces
    # -----------------------------------------------------

    command = re.sub(
        r"\s+",
        " ",
        command
    ).strip()

    print("Normalized:", command)

    return command


# =========================================================
# FORMAT EXPRESSION FOR DISPLAY
# =========================================================

def format_expression(expression):

    display = expression

    display = display.replace(
        "**",
        " ^ "
    )

    display = display.replace(
        "*",
        " × "
    )

    display = display.replace(
        "/",
        " ÷ "
    )

    display = display.replace(
        "+",
        " + "
    )

    display = display.replace(
        "-",
        " − "
    )

    display = display.replace(
        "%",
        " % "
    )

    display = re.sub(
        r"\s+",
        " ",
        display
    ).strip()

    return display


# =========================================================
# SAFE CALCULATION
# =========================================================

def safe_calculate(expression):

    try:

        result = eval(
            expression,
            {
                "__builtins__": None
            },
            {
                "sqrt": math.sqrt,
                "sin": math.sin,
                "cos": math.cos,
                "tan": math.tan,
                "log": math.log10,
                "ln": math.log,
                "factorial": math.factorial,
                "pi": math.pi,
                "e": math.e
            }
        )

        return result

    except ZeroDivisionError:

        raise ValueError(
            "Cannot divide by zero"
        )

    except Exception:

        raise ValueError(
            "Invalid calculation"
        )


# =========================================================
# PROCESS VOICE COMMAND
# =========================================================

def process_voice_command(command):

    global expression

    command = command.lower().strip()

    print(
        "\n=============================="
    )

    print(
        "You said:",
        command
    )

    # -----------------------------------------------------
    # EXIT
    # -----------------------------------------------------

    if any(
        word in command
        for word in [
            "exit",
            "quit",
            "close calculator",
            "stop calculator"
        ]
    ):

        speak("Goodbye")

        root.after(
            500,
            root.destroy
        )

        return

    # -----------------------------------------------------
    # CLEAR
    # -----------------------------------------------------

    if (
        command == "clear"
        or "clear calculator" in command
        or "clear all" in command
    ):

        clear_calculator()

        speak(
            "Calculator cleared"
        )

        return

    # -----------------------------------------------------
    # BACKSPACE
    # -----------------------------------------------------

    if (
        "backspace" in command
        or "delete" in command
    ):

        backspace()

        speak(
            "Deleted"
        )

        return

    # -----------------------------------------------------
    # SCIENTIFIC OPERATIONS
    # -----------------------------------------------------

    handle_scientific_voice(
        command
    )

    # If scientific operation was handled,
    # don't continue.
    if scientific_handled[0]:

        scientific_handled[0] = False

        return

    # -----------------------------------------------------
    # NORMAL CALCULATION
    # -----------------------------------------------------

    normalized = normalize_voice_command(
        command
    )

    # -----------------------------------------------------
    # Check if valid math expression
    # -----------------------------------------------------

    if not re.search(
        r"\d",
        normalized
    ):

        update_voice_status(
            "I could not find a calculation"
        )

        return

    # -----------------------------------------------------
    # Only allow safe calculator characters
    # -----------------------------------------------------

    if not re.fullmatch(
        r"[0-9+\-*/%().\s]+",
        normalized
    ):

        update_voice_status(
            "I could not understand the calculation"
        )

        print(
            "Invalid normalized command:",
            normalized
        )

        return

    try:

        # -------------------------------------------------
        # Display expression
        # -------------------------------------------------

        display = format_expression(
            normalized
        )

        expression_var.set(
            display + " ="
        )

        status_label.config(
            text=f"You said: {command}",
            fg="#777777"
        )

        # -------------------------------------------------
        # Calculate
        # -------------------------------------------------

        result = safe_calculate(
            normalized
        )

        if isinstance(result, float):

            if result.is_integer():

                result = int(result)

            else:

                result = round(
                    result,
                    6
                )

        # -------------------------------------------------
        # Show result
        # -------------------------------------------------

        result_label.config(
            text=str(result)
        )

        expression = str(result)

        # -------------------------------------------------
        # Speak
        # -------------------------------------------------

        speak(
            f"The answer is {result}"
        )

    except ValueError as e:

        messagebox.showerror(
            "Calculation Error",
            str(e)
        )

        speak(
            str(e)
        )

    except Exception as e:

        print(
            "Error:",
            e
        )

        speak(
            "I could not calculate that"
        )


# =========================================================
# SCIENTIFIC VOICE HANDLER
# =========================================================

scientific_handled = [False]


def handle_scientific_voice(command):

    numbers = extract_numbers_from_voice(
        command
    )

    if not numbers:
        return

    value = numbers[0]

    # -----------------------------------------------------
    # Square root
    # -----------------------------------------------------

    if (
    "square root" in command
    or "root of" in command
    or command.startswith("root ")
    or command.startswith("root")
):

        scientific_handled[0] = True

        if value < 0:

            speak(
                "Cannot calculate square root of a negative number"
            )

            return

        result = math.sqrt(value)

        show_scientific_result(
            f"√{value}",
            result
        )

    # -----------------------------------------------------
    # Square
    # -----------------------------------------------------

    elif (
        "square" in command
        and "square root" not in command
    ):

        scientific_handled[0] = True

        result = value ** 2

        show_scientific_result(
            f"{value}²",
            result
        )

    # -----------------------------------------------------
    # Cube
    # -----------------------------------------------------

    elif "cube" in command:

        scientific_handled[0] = True

        result = value ** 3

        show_scientific_result(
            f"{value}³",
            result
        )

    # -----------------------------------------------------
    # Sine
    # -----------------------------------------------------

    elif (
        "sine" in command
        or re.search(r"\bsin\b", command)
    ):

        scientific_handled[0] = True

        result = math.sin(
            math.radians(value)
        )

        show_scientific_result(
            f"sin({value})",
            result
        )

    # -----------------------------------------------------
    # Cosine
    # -----------------------------------------------------

    elif (
        "cosine" in command
        or re.search(r"\bcos\b", command)
    ):

        scientific_handled[0] = True

        result = math.cos(
            math.radians(value)
        )

        show_scientific_result(
            f"cos({value})",
            result
        )

    # -----------------------------------------------------
    # Tangent
    # -----------------------------------------------------

    elif (
        "tangent" in command
        or re.search(r"\btan\b", command)
    ):

        scientific_handled[0] = True

        result = math.tan(
            math.radians(value)
        )

        show_scientific_result(
            f"tan({value})",
            result
        )

    # -----------------------------------------------------
    # Natural log
    # -----------------------------------------------------

    elif (
        "natural log" in command
        or re.search(r"\bln\b", command)
    ):

        scientific_handled[0] = True

        if value <= 0:

            speak(
                "Natural logarithm is undefined"
            )

            return

        result = math.log(value)

        show_scientific_result(
            f"ln({value})",
            result
        )

    # -----------------------------------------------------
    # Log
    # -----------------------------------------------------

    elif (
        re.search(r"\blog\b", command)
        and "natural log" not in command
    ):

        scientific_handled[0] = True

        if value <= 0:

            speak(
                "Logarithm is undefined"
            )

            return

        result = math.log10(value)

        show_scientific_result(
            f"log({value})",
            result
        )

    # -----------------------------------------------------
    # Factorial
    # -----------------------------------------------------

    elif "factorial" in command:

        scientific_handled[0] = True

        if value < 0 or value != int(value):

            speak(
                "Factorial requires a non negative whole number"
            )

            return

        result = math.factorial(
            int(value)
        )

        show_scientific_result(
            f"{int(value)}!",
            result
        )


def show_scientific_result(
    display_expression,
    result
):

    global expression

    if isinstance(result, float):

        if result.is_integer():

            result = int(result)

        else:

            result = round(
                result,
                6
            )

    expression_var.set(
        display_expression + " ="
    )

    result_label.config(
        text=str(result)
    )

    expression = str(result)

    speak(
        f"The answer is {result}"
    )


# =========================================================
# EXTRACT NUMBERS FROM VOICE
# =========================================================

def extract_numbers_from_voice(command):

    converted = convert_word_numbers(
        command
    )

    numbers = re.findall(
        r"-?\d+(?:\.\d+)?",
        converted
    )

    return [
        float(n)
        for n in numbers
    ]


# =========================================================
# MICROPHONE
# =========================================================

def voice_calculate():

    voice_button.config(
        text="🔴 Listening...",
        bg="#FF5252"
    )

    status_label.config(
        text="Listening... Speak now",
        fg="#FF5252"
    )

    threading.Thread(
        target=listen_from_microphone,
        daemon=True
    ).start()


def listen_from_microphone():

    try:

        with sr.Microphone() as source:

            recognizer.adjust_for_ambient_noise(
                source,
                duration=0.5
            )

            audio = recognizer.listen(
                source,
                timeout=7,
                phrase_time_limit=10
            )

        command = recognizer.recognize_google(
            audio
        )

        root.after(
            0,
            lambda: process_voice_command(
                command
            )
        )

    except sr.WaitTimeoutError:

        root.after(
            0,
            lambda: update_voice_status(
                "No speech detected"
            )
        )

    except sr.UnknownValueError:

        root.after(
            0,
            lambda: update_voice_status(
                "Sorry, I couldn't understand"
            )
        )

    except sr.RequestError:

        root.after(
            0,
            lambda: update_voice_status(
                "Speech service unavailable"
            )
        )

    except Exception as e:

        print(
            "Microphone error:",
            e
        )

        root.after(
            0,
            lambda: update_voice_status(
                "Microphone error"
            )
        )


def update_voice_status(message):

    voice_button.config(
        text="🎤 Voice",
        bg="#7C4DFF"
    )

    status_label.config(
        text=message,
        fg="#777777"
    )

    speak(message)


# =========================================================
# NORMAL BUTTON CALCULATOR
# =========================================================

def button_click(value):

    global expression

    expression += str(value)

    expression_var.set(
        expression
    )


def clear_calculator():

    global expression

    expression = ""

    expression_var.set(
        "0"
    )

    result_label.config(
        text="0"
    )

    status_label.config(
        text="Ready",
        fg="#777777"
    )


def backspace():

    global expression

    expression = expression[:-1]

    if expression:

        expression_var.set(
            expression
        )

    else:

        expression_var.set(
            "0"
        )


def calculate_button():

    global expression

    if not expression:
        return

    try:

        result = safe_calculate(
            expression
        )

        if isinstance(result, float):

            if result.is_integer():

                result = int(result)

            else:

                result = round(
                    result,
                    6
                )

        expression_var.set(
            expression + " ="
        )

        result_label.config(
            text=str(result)
        )

        expression = str(result)

        speak(
            f"The answer is {result}"
        )

    except ValueError as e:

        messagebox.showerror(
            "Error",
            str(e)
        )


# =========================================================
# SCIENTIFIC BUTTON
# =========================================================

def scientific_operation(operation):

    global expression

    try:

        value = float(expression)

        if operation == "sqrt":

            if value < 0:
                raise ValueError(
                    "Invalid square root"
                )

            result = math.sqrt(value)

            display = f"√{value}"

        elif operation == "square":

            result = value ** 2

            display = f"{value}²"

        elif operation == "cube":

            result = value ** 3

            display = f"{value}³"

        elif operation == "sin":

            result = math.sin(
                math.radians(value)
            )

            display = f"sin({value})"

        elif operation == "cos":

            result = math.cos(
                math.radians(value)
            )

            display = f"cos({value})"

        elif operation == "tan":

            result = math.tan(
                math.radians(value)
            )

            display = f"tan({value})"

        elif operation == "log":

            if value <= 0:
                raise ValueError(
                    "Logarithm is undefined"
                )

            result = math.log10(value)

            display = f"log({value})"

        elif operation == "ln":

            if value <= 0:
                raise ValueError(
                    "Natural logarithm is undefined"
                )

            result = math.log(value)

            display = f"ln({value})"

        elif operation == "factorial":

            if value < 0 or value != int(value):

                raise ValueError(
                    "Factorial requires a whole number"
                )

            result = math.factorial(
                int(value)
            )

            display = f"{int(value)}!"

        else:

            return

        if isinstance(result, float):

            if result.is_integer():

                result = int(result)

            else:

                result = round(
                    result,
                    6
                )

        expression = str(result)

        expression_var.set(
            display + " ="
        )

        result_label.config(
            text=str(result)
        )

        speak(
            f"The answer is {result}"
        )

    except ValueError as e:

        messagebox.showerror(
            "Error",
            str(e)
        )


# =========================================================
# MAIN WINDOW
# =========================================================

root = tk.Tk()

root.title(
    "Voice Scientific Calculator"
)

root.geometry(
    "470x720"
)

root.resizable(
    False,
    False
)

root.configure(
    bg="#101322"
)


# =========================================================
# HEADER
# =========================================================

header = tk.Frame(
    root,
    bg="#171A2B",
    height=80
)

header.pack(
    fill="x"
)


title_label = tk.Label(
    header,
    text="🧮 Voice Calculator",
    font=("Arial", 22, "bold"),
    bg="#171A2B",
    fg="white"
)

title_label.pack(
    pady=(15, 0)
)


subtitle_label = tk.Label(
    header,
    text="Scientific • Voice • Smart",
    font=("Arial", 10),
    bg="#171A2B",
    fg="#A8A8BA"
)

subtitle_label.pack()


# =========================================================
# DISPLAY
# =========================================================

display_frame = tk.Frame(
    root,
    bg="#20243A"
)

display_frame.pack(
    padx=15,
    pady=15,
    fill="x"
)


expression_var = tk.StringVar(
    value="0"
)


expression_label = tk.Label(
    display_frame,
    textvariable=expression_var,
    font=("Arial", 25, "bold"),
    bg="#20243A",
    fg="#B8B9FF",
    anchor="e",
    justify="right"
)

expression_label.pack(
    padx=15,
    pady=(20, 0),
    fill="x"
)


result_label = tk.Label(
    display_frame,
    text="0",
    font=("Arial", 34, "bold"),
    bg="#20243A",
    fg="white",
    anchor="e"
)

result_label.pack(
    padx=15,
    pady=(0, 20),
    fill="x"
)


# =========================================================
# STATUS
# =========================================================

status_label = tk.Label(
    root,
    text="Ready",
    font=("Arial", 10),
    bg="#101322",
    fg="#777777"
)

status_label.pack(
    pady=(0, 8)
)


# =========================================================
# VOICE BUTTON
# =========================================================

voice_button = tk.Button(
    root,
    text="🎤 Voice",
    font=("Arial", 14, "bold"),
    bg="#7C4DFF",
    fg="white",
    activebackground="#651FFF",
    activeforeground="white",
    bd=0,
    cursor="hand2",
    command=voice_calculate
)

voice_button.pack(
    padx=15,
    pady=(0, 12),
    fill="x",
    ipady=10
)


# =========================================================
# BUTTON FRAME
# =========================================================

button_frame = tk.Frame(
    root,
    bg="#101322"
)

button_frame.pack(
    padx=15,
    fill="both",
    expand=True
)


for row in range(6):

    button_frame.grid_rowconfigure(
        row,
        weight=1
    )


for column in range(4):

    button_frame.grid_columnconfigure(
        column,
        weight=1
    )


# =========================================================
# CREATE BUTTON
# =========================================================

def create_button(
    text,
    row,
    column,
    command,
    bg="#252A40",
    fg="white"
):

    button = tk.Button(
        button_frame,
        text=text,
        font=("Arial", 13, "bold"),
        bg=bg,
        fg=fg,
        activebackground="#3B4160",
        activeforeground="white",
        bd=0,
        relief="flat",
        cursor="hand2",
        command=command
    )

    button.grid(
        row=row,
        column=column,
        padx=4,
        pady=4,
        sticky="nsew"
    )

    return button


# =========================================================
# SCIENTIFIC ROW 1
# =========================================================

create_button(
    "√",
    0,
    0,
    lambda: scientific_operation("sqrt"),
    "#353B5B"
)

create_button(
    "x²",
    0,
    1,
    lambda: scientific_operation("square"),
    "#353B5B"
)

create_button(
    "x³",
    0,
    2,
    lambda: scientific_operation("cube"),
    "#353B5B"
)

create_button(
    "⌫",
    0,
    3,
    backspace,
    "#FF7043"
)


# =========================================================
# SCIENTIFIC ROW 2
# =========================================================

create_button(
    "sin",
    1,
    0,
    lambda: scientific_operation("sin"),
    "#303652"
)

create_button(
    "cos",
    1,
    1,
    lambda: scientific_operation("cos"),
    "#303652"
)

create_button(
    "tan",
    1,
    2,
    lambda: scientific_operation("tan"),
    "#303652"
)

create_button(
    "AC",
    1,
    3,
    clear_calculator,
    "#FF5252"
)


# =========================================================
# SCIENTIFIC ROW 3
# =========================================================

create_button(
    "log",
    2,
    0,
    lambda: scientific_operation("log"),
    "#303652"
)

create_button(
    "ln",
    2,
    1,
    lambda: scientific_operation("ln"),
    "#303652"
)

create_button(
    "!",
    2,
    2,
    lambda: scientific_operation("factorial"),
    "#303652"
)

create_button(
    "÷",
    2,
    3,
    lambda: button_click("/"),
    "#7C4DFF"
)


# =========================================================
# NUMBER ROWS
# =========================================================

create_button(
    "7",
    3,
    0,
    lambda: button_click("7")
)

create_button(
    "8",
    3,
    1,
    lambda: button_click("8")
)

create_button(
    "9",
    3,
    2,
    lambda: button_click("9")
)

create_button(
    "×",
    3,
    3,
    lambda: button_click("*"),
    "#7C4DFF"
)


create_button(
    "4",
    4,
    0,
    lambda: button_click("4")
)

create_button(
    "5",
    4,
    1,
    lambda: button_click("5")
)

create_button(
    "6",
    4,
    2,
    lambda: button_click("6")
)

create_button(
    "−",
    4,
    3,
    lambda: button_click("-"),
    "#7C4DFF"
)


create_button(
    "1",
    5,
    0,
    lambda: button_click("1")
)

create_button(
    "2",
    5,
    1,
    lambda: button_click("2")
)

create_button(
    "3",
    5,
    2,
    lambda: button_click("3")
)

create_button(
    "+",
    5,
    3,
    lambda: button_click("+"),
    "#7C4DFF"
)


# =========================================================
# BOTTOM BUTTONS
# =========================================================

bottom_frame = tk.Frame(
    root,
    bg="#101322"
)

bottom_frame.pack(
    padx=19,
    pady=8,
    fill="x"
)


zero_button = tk.Button(
    bottom_frame,
    text="0",
    font=("Arial", 15, "bold"),
    bg="#252A40",
    fg="white",
    bd=0,
    command=lambda: button_click("0")
)

zero_button.pack(
    side="left",
    expand=True,
    fill="x",
    padx=4,
    ipady=10
)


dot_button = tk.Button(
    bottom_frame,
    text=".",
    font=("Arial", 15, "bold"),
    bg="#252A40",
    fg="white",
    bd=0,
    command=lambda: button_click(".")
)

dot_button.pack(
    side="left",
    expand=True,
    fill="x",
    padx=4,
    ipady=10
)


equals_button = tk.Button(
    bottom_frame,
    text="=",
    font=("Arial", 15, "bold"),
    bg="#00C853",
    fg="white",
    activebackground="#00A844",
    bd=0,
    command=calculate_button
)

equals_button.pack(
    side="left",
    expand=True,
    fill="x",
    padx=4,
    ipady=10
)


# =========================================================
# KEYBOARD SUPPORT
# =========================================================

def keyboard_input(event):

    key = event.char

    if key in "0123456789.+-*/%":

        button_click(key)

    elif event.keysym == "Return":

        calculate_button()

    elif event.keysym == "BackSpace":

        backspace()

    elif event.keysym == "Escape":

        clear_calculator()


root.bind(
    "<Key>",
    keyboard_input
)


# =========================================================
# START
# =========================================================

root.mainloop()