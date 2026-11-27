import tkinter as tk
from tkinter import scrolledtext
import threading
import queue
from io import BytesIO
from PIL import Image, ImageTk

import requests

# ==============================================================================
input_queue = queue.Queue()       # Überträgt Eingaben aus dem GUI-Feld an gui_input()
stop_event = threading.Event()     # Signalisiert dem Hintergrund-Thread, bei Restart abzubrechen
image_references = []             # Hält Referenzen auf geladene Bilder (verhindert Garbage Collection)


class ProgramRestarted(Exception):
    """Eigene Ausnahme, um einen laufenden Durchlauf bei einem Neustart sauber abzubrechen."""
    pass


def gui_input(prompt=""):
    """Ersetzt die klassische input()-Funktion und wartet auf eine Eingabe in der GUI."""
    if stop_event.is_set():
        raise ProgramRestarted()

    # Frage im Log anzeigen sowie Eingabefeld und Senden-Button aktivieren
    root.after(0, lambda: append_to_log(f"\n❓ {prompt}\n", "question"))
    root.after(0, lambda: input_entry.config(state="normal"))
    root.after(0, lambda: send_btn.config(state="normal"))
    root.after(0, lambda: input_entry.focus())

    # Warteschleife: Prüft regelmäßig, ob ein Neustart ausgelöst wurde oder eine Eingabe vorliegt
    while True:
        if stop_event.is_set():
            raise ProgramRestarted()
        try:
            user_val = input_queue.get(timeout=0.1)
            root.after(0, lambda: append_to_log(f"➤ Deine Antwort: {user_val}\n", "user"))
            return user_val
        except queue.Empty:
            continue


def gui_print(*args, **kwargs):
    """Ersetzt print() und leitet Listen, Bild-URLs und Texte an die passenden GUI-Bereiche."""
    if stop_event.is_set():
        raise ProgramRestarted()

    for item in args:
        # 1. Fall: Antwort der Dog CEO API mit Bild-URL(s)
        if isinstance(item, dict) and "message" in item and item.get("status") == "success":
            urls = item["message"]
            # Falls nur ein einzelner Link als String kommt, in eine Liste packen
            if isinstance(urls, str):
                urls = [urls]
            root.after(0, lambda u=urls: display_images(u))
            root.after(0, lambda u=urls: append_to_log(f"🖼️ {len(u)} Bild(er) geladen!\n", "info"))

        # 2. Fall: Liste mit Rassen oder Unterrassen -> rechts in der Listbox anzeigen
        elif isinstance(item, list):
            root.after(0, lambda lst=item: update_right_list(lst))
            root.after(0, lambda: append_to_log("📋 Liste wurde rechts aktualisiert.\n", "info"))

        # 3. Fall: Einfacher Text oder sonstige Ausgaben -> ins Protokollfenster schreiben
        else:
            root.after(0, lambda txt=str(item): append_to_log(f"{txt}\n", "normal"))

#=====================================================================================================================

# handwritten code- keine KI
def run_my_own_code():

    input = gui_input
    print = gui_print

    url_breeds_list = "https://dog.ceo/api/breeds/list/all"
    list_data = requests.get(url_breeds_list)
    list_data = list_data.json()

    dictionary = list_data["message"] #alle breeds und subbreeds 

    #Benutzer Abfrage welche Rasse
    breed = input("What dog breed would you like to see?").strip().lower() 
    #strip verhindert dass leerzeichen zu fehlern führen, lower wandelt großbuchstaben in kleine um


    dictionary_breed = sorted(dictionary.keys())

    #prüfen ob die angegebene rasse im dictionary verfügbar ist
    if (breed in dictionary):

        question_sub_breed = input("""Would you like to add a sub-breed? For example: sub-breed: yorkshire breed: terrier"
    If not just type 'no' , if yes please enter the sub-breed or just type 'yes' to get a list of the availible sub-breeds. """).strip().lower() 

        if (question_sub_breed == "no"):
            #anzahl der bilder abfragen
            amount =  int(input("How many pictures would you like to get?"))
            url_no_sub = f"https://dog.ceo/api/breed/{breed}/images/random/{amount}"
            data_no_sub = requests.get(url_no_sub)
            data_no_sub = data_no_sub.json() 
            print(data_no_sub) 

        elif (question_sub_breed == "yes"):
            if dictionary[breed]: #überprüft ob ein value(sub breed) eintrag zum key(breed) vorhanden ist
                answer = input("Would you like to see the list of sub-breeds for your dog type? ").strip().lower()
                if (answer == "yes"):
                    print(dictionary[breed])#nur die unterklassen der eingegebenen Rasse werden angezeigt
                
                else:
                    print("byebye")   
            else: 
                print("""This breed has no sub-breed, sorry :( ...get some pictures of the main breed instead :)""")
                url_no_sub = f"https://dog.ceo/api/breed/{breed}/images/random/3"
                data_no_sub = requests.get(url_no_sub)
                data_no_sub = data_no_sub.json() 
                print(data_no_sub)    

        else:
            sub_breed = question_sub_breed

            if(sub_breed in dictionary[breed]):#nur die unterklassen der eingegebenen rasse werden angezeigt
                #anzahl der bilder abfragen
                amount =  int(input("How many pictures would you like to get? Please answer with a number, e.g. 3"))
                #Url der API
                url = f"https://dog.ceo/api/breed/{breed}/{sub_breed}/images/random/{amount}" 
                data = requests.get(url)
                data = data.json()   
                #Daten anzeigen(als links)
                print(data)

            else:
                print("Entered sub-breed not availiable.")
                if dictionary[breed]: #überprüft ob ein value(sub breed) eintrag zum key(breed) vorhanden ist
                    answer = input("Would you like to see the list of sub-breeds for your dog type? ").strip().lower()

                    if (answer == "yes"):
                        print(dictionary[breed])#nur die unterklassen der eingegebenen Rasse werden angezeigt
                
                    else:
                        print("byebye")
                else: 
                    print("""This breed has no sub-breed, sorry :( ...get some pictures of the main breed instead :)""")
                    url_no_sub = f"https://dog.ceo/api/breed/{breed}/images/random/3"
                    data_no_sub = requests.get(url_no_sub)
                    data_no_sub = data_no_sub.json() 
                    print(data_no_sub) 
    else:
        print("Entered breed is not availible. Please enter a breed or take a look at the breed list :)")
        question_breed = input("Would you like to view the breed list? Answer with 'yes' or 'no' ").lower().strip()

        if(question_breed == "yes"):
            print(dictionary_breed)

        else:
            print("Byebye")

#====================================================================================================================================
def append_to_log(text, tag="normal"):
    """Fügt Text am Ende des Protokollfensters hinzu und scrollt automatisch nach unten."""
    log_text.config(state="normal")
    log_text.insert(tk.END, text, tag)
    log_text.see(tk.END)
    log_text.config(state="disabled")


def update_right_list(items):
    """Leert die rechte Liste und füllt sie mit neuen Einträgen (Rassen oder Unterrassen)."""
    listbox.delete(0, tk.END)
    for item in items:
        listbox.insert(tk.END, f" • {item}")


def display_images(urls):
    """Lädt Bilder aus einer Liste von URLs herunter und zeigt sie im Raster an."""
    # Vorherige Bilder aus dem Container entfernen
    for widget in image_container.winfo_children():
        widget.destroy()
    image_references.clear()

    def load_images_worker():
        """Lädt Bilder im Hintergrund, damit die GUI beim Download nicht stockt."""
        row, col = 0, 0
        for url in urls:
            if stop_event.is_set():
                return
            try:
                response = requests.get(url, timeout=10)
                img_data = Image.open(BytesIO(response.content))
                # Größe auf maximal 250x250 Pixel begrenzen (Seitenverhältnis bleibt erhalten)
                img_data.thumbnail((250, 250))
                photo = ImageTk.PhotoImage(img_data)

                def add_label(p=photo, r=row, c=col):
                    image_references.append(p)
                    lbl = tk.Label(image_container, image=p, bg="#f0f0f0", bd=2, relief="groove")
                    lbl.grid(row=r, column=c, padx=8, pady=8)

                root.after(0, add_label)

                # Nach 3 Bildern pro Zeile in die nächste Zeile wechseln
                col += 1
                if col >= 3:
                    col = 0
                    row += 1
            except Exception as e:
                root.after(0, lambda err=e: append_to_log(f"Fehler beim Laden eines Bildes: {err}\n", "error"))

    threading.Thread(target=load_images_worker, daemon=True).start()


def submit_input(event=None):
    """Liest den Text aus dem Eingabefeld aus, sperrt es vorübergehend und legt den Wert in die Queue."""
    val = input_entry.get()
    input_entry.delete(0, tk.END)
    input_entry.config(state="disabled")
    send_btn.config(state="disabled")
    input_queue.put(val)


def thread_wrapper():
    """Führt run_my_own_code() aus und fängt Abbrüche oder Eingabefehler sauber ab."""
    try:
        run_my_own_code()
        root.after(0, lambda: append_to_log("\n✅ Programm beendet. Klicke auf 'Restart' für einen neuen Durchlauf.\n", "info"))
    except ProgramRestarted:
        # Erwarteter Abbruch bei einem Neustart durch den Benutzer
        pass
    except ValueError:
        # Tritt z. B. auf, wenn bei der Bildanzahl keine gültige Zahl eingegeben wurde
        root.after(0, lambda: append_to_log("\n⚠️ Ungültige Eingabe (bitte eine Zahl eingeben). Klicke auf 'Restart'.\n", "error"))
    except Exception as e:
        root.after(0, lambda err=e: append_to_log(f"\n⚠️ Fehler: {err}\n", "error"))
    finally:
        # Eingabefeld nach Programmende wieder deaktivieren
        root.after(0, lambda: input_entry.config(state="disabled"))
        root.after(0, lambda: send_btn.config(state="disabled"))


def start_or_restart():
    """Setzt die GUI zurück und startet run_my_own_code() in einem neuen Thread."""
    global stop_event, input_queue

    # Aktuellen Hintergrund-Thread stoppen und Eingabewarteschlange leeren
    stop_event.set()
    input_queue = queue.Queue()

    # Protokoll, rechte Liste, Bilder und Eingabefeld zurücksetzen
    log_text.config(state="normal")
    log_text.delete(1.0, tk.END)
    log_text.config(state="disabled")

    listbox.delete(0, tk.END)
    for widget in image_container.winfo_children():
        widget.destroy()
    image_references.clear()

    input_entry.delete(0, tk.END)
    input_entry.config(state="disabled")
    send_btn.config(state="disabled")

    # Kurz warten, bis der alte Thread das Stopp-Signal verarbeitet hat, dann neu starten
    def launch():
        global stop_event
        stop_event = threading.Event()
        append_to_log("🐶 Lade Hunderassen-Datenbank...\n", "info")
        threading.Thread(target=thread_wrapper, daemon=True).start()

    root.after(150, launch)


# ==============================================================================
# HAUPTFENSTER AUFBAUEN (Tkinter-Layout)
# ==============================================================================
root = tk.Tk()
root.title("Dog Breed Explorer")
root.geometry("1150x750")
root.configure(bg="#e8ecf1")

# --- Obere Leiste: Titel links, Restart-Button rechts ---
top_frame = tk.Frame(root, bg="#2c3e50", pady=10, padx=15)
top_frame.pack(fill=tk.X)

title_lbl = tk.Label(top_frame, text="🐾 Dog Breed Viewer", font=("Arial", 16, "bold"), fg="white", bg="#2c3e50")
title_lbl.pack(side=tk.LEFT)

restart_btn = tk.Button(
    top_frame, text="🔄 Restart Programm", font=("Arial", 11, "bold"),
    bg="#e74c3c", fg="white", activebackground="#c0392b", activeforeground="white",
    padx=12, pady=4, relief="flat", cursor="hand2", command=start_or_restart
)
restart_btn.pack(side=tk.RIGHT)

# --- Hauptbereich: Links Dialog + Bilder | Rechts Rassen- / Unterrassenliste ---
main_frame = tk.Frame(root, bg="#e8ecf1")
main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

# Linke Spalte
left_frame = tk.Frame(main_frame, bg="#e8ecf1")
left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

# Oberes Textfeld für Fragen, Antworten und Statusmeldungen
log_text = scrolledtext.ScrolledText(left_frame, height=10, font=("Arial", 11), wrap=tk.WORD, state="disabled", bg="white")
log_text.pack(fill=tk.X, pady=(0, 8))
log_text.tag_config("question", foreground="#1a5276", font=("Arial", 11, "bold"))
log_text.tag_config("user", foreground="#1e8449", font=("Arial", 11, "italic"))
log_text.tag_config("info", foreground="#7f8c8d")
log_text.tag_config("error", foreground="#c0392b", font=("Arial", 11, "bold"))

# Eingabezeile (Textfeld + Senden-Button, funktioniert auch mit der Enter-Taste)
input_frame = tk.Frame(left_frame, bg="#e8ecf1")
input_frame.pack(fill=tk.X, pady=(0, 10))

input_entry = tk.Entry(input_frame, font=("Arial", 12), state="disabled")
input_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, ipady=5, padx=(0, 8))
input_entry.bind("<Return>", submit_input)

send_btn = tk.Button(
    input_frame, text="Senden", font=("Arial", 11, "bold"),
    bg="#2980b9", fg="white", padx=15, pady=4, relief="flat", state="disabled", command=submit_input
)
send_btn.pack(side=tk.RIGHT)

# Unterer Bereich: Scrollbarer Bildbereich für geladene Hundebilder
img_outer_frame = tk.LabelFrame(left_frame, text=" Bilder ", font=("Arial", 10, "bold"), bg="white", fg="#2c3e50")
img_outer_frame.pack(fill=tk.BOTH, expand=True)

canvas = tk.Canvas(img_outer_frame, bg="white", highlightthickness=0)
scrollbar_y = tk.Scrollbar(img_outer_frame, orient="vertical", command=canvas.yview)
image_container = tk.Frame(canvas, bg="white")

image_container.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
canvas.create_window((0, 0), window=image_container, anchor="nw")
canvas.configure(yscrollcommand=scrollbar_y.set)

canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)

# Rechte Spalte: Anzeige für Rassen- und Unterrassenlisten
right_frame = tk.LabelFrame(main_frame, text=" Rassen / Unterrassen ", font=("Arial", 11, "bold"), bg="white", fg="#2c3e50", width=260)
right_frame.pack(side=tk.RIGHT, fill=tk.Y)
right_frame.pack_propagate(False)

list_scroll = tk.Scrollbar(right_frame)
list_scroll.pack(side=tk.RIGHT, fill=tk.Y)

listbox = tk.Listbox(right_frame, font=("Arial", 11), yscrollcommand=list_scroll.set, bd=0, highlightthickness=0, selectbackground="#3498db")
listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)
list_scroll.config(command=listbox.yview)

# Programm beim Start des Fensters automatisch einmal ausführen
start_or_restart()
root.mainloop()