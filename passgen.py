import tkinter as tk
from tkinter import filedialog, messagebox
import random
import math

# =========================
# GLOBAL SAFE STORAGE
# =========================
wordlist = []
results_store = []

SYMBOLS = "!@#$%^&*()-_=+[]{}|;:'\",<.>/?`~"
CHARSET = 94


# =========================
# SAFE GETTERS (FIX CRASHES)
# =========================
def get_int(entry, default):
    try:
        return int(entry.get())
    except:
        return default


def get_num_range():
    return get_int(min_num, 1), get_int(max_num, 9999)


def get_len_range():
    return get_int(min_len, 8), get_int(max_len, 16)


# =========================
# LANGUAGE SYSTEM
# =========================
LANG_BANKS = {
    "english": ["shadow", "wolf", "river", "storm", "night", "fire", "sky", "dragon"],
    "spanish": ["lobo", "sombra", "fuego", "noche", "rio", "tormenta", "cielo", "dragon"],
    "german": ["schatten", "wolf", "feuer", "nacht", "fluss", "sturm", "himmel", "drache"],
    "french": ["ombre", "loup", "feu", "nuit", "rivière", "tempête", "ciel", "dragon"]
}


def pick_word():
    lang = lang_var.get()
    if lang == "mixed":
        bank = random.choice(list(LANG_BANKS.values()))
    else:
        bank = LANG_BANKS.get(lang, LANG_BANKS["english"])
    return random.choice(bank)


# =========================
# LEET
# =========================
def leet(word):
    table = {"a":"@", "e":"3", "i":"1", "o":"0", "s":"$", "t":"7"}
    return "".join(table.get(c.lower(), c) for c in word)


# =========================
# LENGTH CONTROL (SAFE)
# =========================
def apply_length(pwd):
    mn, mx = get_len_range()
    target = random.randint(mn, mx)

    while len(pwd) < target:
        pwd += random.choice("abcdefghijklmnopqrstuvwxyz0123456789")

    return pwd[:target]


# =========================
# HUMAN PASSWORD
# =========================
def human_password():
    w1 = pick_word()
    w2 = pick_word()

    base = w2 + w1 if shuffle_var.get() else w1 + w2

    if cap_var.get():
        base = base.capitalize()

    pwd = base

    if number_var.get():
        mn, mx = get_num_range()
        pwd += str(random.randint(mn, mx))

    if symbol_var.get():
        pwd += random.choice(SYMBOLS)

    return apply_length(pwd)


# =========================
# VARIATION ENGINE
# =========================
def generate_variations(base, count):
    out = set()

    for _ in range(count * 3):

        pwd = base

        mode = random.choice(["lower", "upper", "cap", "mix"])

        if mode == "lower":
            pwd = pwd.lower()
        elif mode == "upper":
            pwd = pwd.upper()
        elif mode == "cap":
            pwd = pwd.capitalize()
        else:
            pwd = "".join(c.upper() if random.random() > 0.5 else c.lower() for c in pwd)

        if random.random() > 0.5:
            pwd += leet(pick_word())

        if number_var.get():
            mn, mx = get_num_range()
            pwd += str(random.randint(mn, mx))

        if symbol_var.get():
            pwd += random.choice(SYMBOLS)

        pwd = apply_length(pwd)

        out.add(pwd)

        if len(out) >= count:
            break

    return list(out)


# =========================
# ANALYZER
# =========================
def analyze(pwd):
    entropy = len(pwd) * math.log2(CHARSET)

    score = 0
    if len(pwd) >= 12:
        score += 2
    elif len(pwd) >= 8:
        score += 1

    if any(c.isupper() for c in pwd):
        score += 1
    if any(c.isdigit() for c in pwd):
        score += 1
    if any(c in SYMBOLS for c in pwd):
        score += 2

    if score <= 2:
        return entropy, "WEAK"
    elif score <= 4:
        return entropy, "MEDIUM"
    return entropy, "STRONG"


# =========================
# GENERATE
# =========================
def generate():
    output.delete("1.0", tk.END)
    results_store.clear()

    base = base_entry.get().strip()

    count = get_int(count_entry, 20)

    if base:
        results = generate_variations(base, count)
    else:
        results = [human_password() for _ in range(count)]

    for r in results:
        ent, label = analyze(r)
        output.insert(tk.END, f"{r} | {label} | {ent:.1f}\n")
        results_store.append(r)


# =========================
# SAVE
# =========================
def save():
    path = filedialog.asksaveasfilename(defaultextension=".txt")
    if not path:
        return

    clean = list(dict.fromkeys(results_store))

    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(clean))

    messagebox.showinfo("Saved", "Passwords saved successfully")


# =========================
# LOAD WORDLIST
# =========================
def load_wordlist():
    global wordlist

    path = filedialog.askopenfilename(filetypes=[("Text Files", "*.txt")])
    if not path:
        return

    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        wordlist = [w.strip() for w in f if w.strip()]

    messagebox.showinfo("Loaded", f"{len(wordlist)} words loaded")


# =========================
# GUI
# =========================
root = tk.Tk()
root.title("Password Lab FIXED")
root.geometry("900x700")


tk.Label(root, text="🔐 Password Lab FIXED", font=("Arial", 16, "bold")).pack()

# buttons
frame = tk.Frame(root)
frame.pack()

tk.Button(frame, text="Load Wordlist", command=load_wordlist).grid(row=0, column=0)
tk.Button(frame, text="Generate", command=generate).grid(row=0, column=1)
tk.Button(frame, text="Save", command=save).grid(row=0, column=2)


# settings
settings = tk.LabelFrame(root, text="Settings")
settings.pack(fill="x")

count_entry = tk.Entry(settings, width=5)
count_entry.insert(0, "20")
count_entry.grid(row=0, column=0)

number_var = tk.BooleanVar(value=True)
symbol_var = tk.BooleanVar(value=True)
shuffle_var = tk.BooleanVar(value=True)
cap_var = tk.BooleanVar(value=True)

tk.Checkbutton(settings, text="Numbers", variable=number_var).grid(row=0, column=1)
tk.Checkbutton(settings, text="Symbols", variable=symbol_var).grid(row=0, column=2)
tk.Checkbutton(settings, text="Shuffle", variable=shuffle_var).grid(row=0, column=3)
tk.Checkbutton(settings, text="Capitalize", variable=cap_var).grid(row=0, column=4)

tk.Label(settings, text="Base").grid(row=1, column=0)
base_entry = tk.Entry(settings, width=20)
base_entry.grid(row=1, column=1)

# number range (FIXED SAFE)
tk.Label(settings, text="Min Num").grid(row=1, column=2)
min_num = tk.Entry(settings, width=5)
min_num.insert(0, "1")
min_num.grid(row=1, column=3)

tk.Label(settings, text="Max Num").grid(row=1, column=4)
max_num = tk.Entry(settings, width=5)
max_num.insert(0, "9999")
max_num.grid(row=1, column=5)

# length
tk.Label(settings, text="Min Len").grid(row=2, column=0)
min_len = tk.Entry(settings, width=5)
min_len.insert(0, "8")
min_len.grid(row=2, column=1)

tk.Label(settings, text="Max Len").grid(row=2, column=2)
max_len = tk.Entry(settings, width=5)
max_len.insert(0, "16")
max_len.grid(row=2, column=3)

# language
tk.Label(settings, text="Language").grid(row=3, column=0)
lang_var = tk.StringVar(value="english")
tk.OptionMenu(settings, lang_var, "english", "spanish", "german", "french", "mixed").grid(row=3, column=1)


# output
output = tk.Text(root, height=25, font=("Consolas", 10))
output.pack(fill="both", expand=True)

root.mainloop()
