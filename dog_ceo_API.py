import tkinter as tk
from tkinter import scrolledtext
import threading
import queue
from PIL import Image, ImageTk
from io import BytesIO

import requests

# ==============================================================================
# AB HIER STARTET DIE GUI (Schnittstelle zwischen deinem Code und dem Fenster)
# ==============================================================================

# Warteschlangen (Queues) für die Kommunikation zwischen deinem Code und der GUI
input_queue = queue.Queue()
output_queue = queue.Queue()

# Liste, damit Python die geladenen Bilder nicht aus dem Arbeitsspeicher löscht
loaded_images = []

def gui_input(prompt_text=""):
    """Ersetzt das normale input(). Schickt die Frage an die GUI und wartet auf Antwort."""
    # Frage an das Textfenster schicken
    output_queue.put(("TEXT", str(prompt_text)))
    # Eingabefeld in der GUI freischalten
    output_queue.put(("ENABLE_INPUT", True))
    
    # Hier pausiert dein Code so lange, bis der Nutzer im Fenster auf 'Senden' klickt
    user_answer = input_queue.get()
    
    # Wenn der Nutzer auf 'Restart' geklickt hat, wird das Programm hier sauber abgebrochen
    if user_answer == "___RESTART_SIGNAL___":
        raise SystemExit()
        
    # Eigene Antwort zur besseren Übersicht im Textfeld anzeigen
    output_queue.put(("TEXT", f"> {user_answer}\n"))
    return user_answer

def gui_print(*args, **kwargs):
    """Ersetzt das normale print(). Erkennt Listen, Texte und Bild-URLs."""
    for item in args:
        # 1. Fall: Dein Code übergibt die API-Antwort mit den Bild-URLs (ein Dictionary mit 'message')
        if isinstance(item, dict) and "message" in item:
            messages = item["message"]
            # Sicherstellen, dass es eine Liste ist (falls nur 1 Bild angefragt wurde)
            if isinstance(messages, str):
                messages = [messages]
            output_queue.put(("IMAGES", messages))
            
        # 2. Fall: Dein Code übergibt eine Liste (z. B. dictionary_breed oder Sub-Breeds) -> rechts anzeigen
        elif isinstance(item, list):
            output_queue.put(("LIST", item))
            
        # 3. Fall: Ganz normaler Text -> links im Dialogfeld anzeigen
        else:
            output_queue.put(("TEXT", str(item)))

#====================================================================================================================
# handwritten code- keine KI
#====================================================================================================================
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

class DogAppGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Dog Breed Finder")
        self.root.geometry("1050x680")
        
        # Hauptcontainer teilt das Fenster in links (Dialog + Bilder) und rechts (Listen)
        main_pane = tk.PanedWindow(root, orient=tk.HORIZONTAL, sashrelief=tk.RAISED, sashwidth=5)
        main_pane.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        
        left_frame = tk.Frame(main_pane)
        right_frame = tk.LabelFrame(main_pane, text="Lists / Breeds", font=("Arial", 11, "bold"), padx=6, pady=6)
        
        main_pane.add(left_frame, width=760)
        main_pane.add(right_frame, width=270)
        
        # Linker oberer Bereich: Textausgabe für Fragen und Rückmeldungen
        self.text_area = scrolledtext.ScrolledText(left_frame, wrap=tk.WORD, height=11, font=("Arial", 11))
        self.text_area.pack(padx=4, pady=(4, 8), fill=tk.X)
        self.text_area.config(state=tk.DISABLED) # Nutzer kann hier nicht direkt reinschreiben
        
        # Linker mittlerer Bereich: Eingabefeld und Buttons
        input_frame = tk.Frame(left_frame)
        input_frame.pack(padx=4, pady=4, fill=tk.X)
        
        self.entry = tk.Entry(input_frame, font=("Arial", 12))
        self.entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        # Ermöglicht das Absenden mit der Enter-Taste
        self.entry.bind("<Return>", lambda event: self.send_input())
        
        self.send_button = tk.Button(input_frame, text="Send", font=("Arial", 11, "bold"), command=self.send_input)
        self.send_button.pack(side=tk.LEFT, padx=5)
        
        self.restart_button = tk.Button(input_frame, text="Restart", font=("Arial", 11, "bold"), bg="#ffcccc", command=self.restart_program)
        self.restart_button.pack(side=tk.LEFT)
        
        # Linker unterer Bereich: Scrollbarer Bereich für die Hunde-Bilder
        self.canvas = tk.Canvas(left_frame, bg="#f0f0f0")
        self.scrollbar = tk.Scrollbar(left_frame, orient="vertical", command=self.canvas.yview)
        self.image_frame = tk.Frame(self.canvas, bg="#f0f0f0")
        
        # Passt den Scrollbereich automatisch an, wenn neue Bilder dazukommen
        self.image_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.image_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)
        
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(4, 0), pady=8)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=(0, 4), pady=8)
        
        # Rechter Bereich: Übersichtliche Listenanzeige (eine Zeile pro Eintrag)
        self.list_area = scrolledtext.ScrolledText(right_frame, wrap=tk.WORD, font=("Arial", 10), bg="#fafafa")
        self.list_area.pack(fill=tk.BOTH, expand=True)
        self.list_area.config(state=tk.DISABLED)
        
        # Startet deinen Code im Hintergrund und prüft regelmäßig auf neue Nachrichten
        self.start_code_thread()
        self.check_queue()

    def start_code_thread(self):
        """Startet deine Funktion in einem eigenen Thread, damit das Fenster nicht einfriert."""
        self.worker_thread = threading.Thread(target=self.thread_wrapper, daemon=True)
        self.worker_thread.start()

    def thread_wrapper(self):
        """Fängt Fehler (z.B. falsche Zahleneingabe) und den Restart sauber ab."""
        try:
            run_my_own_code()
            output_queue.put(("TEXT", "\n--- Program finished! Click 'Restart' to go again. ---"))
        except SystemExit:
            # Wird ausgelöst, wenn der Restart-Button gedrückt wurde
            pass
        except ValueError:
            # Falls bei der Bildanzahl keine Zahl eingegeben wurde
            output_queue.put(("TEXT", "\nError: Please enter a valid number! Click 'Restart' to try again."))
        except Exception as e:
            output_queue.put(("TEXT", f"\nAn error occurred: {e}"))

    def send_input(self):
        """Liest den Text aus dem Eingabefeld und schickt ihn an deinen Code."""
        text = self.entry.get()
        self.entry.delete(0, tk.END)
        self.entry.config(state=tk.DISABLED)
        self.send_button.config(state=tk.DISABLED)
        input_queue.put(text)

    def restart_program(self):
        """Setzt alles zurück und startet deinen Code komplett neu."""
        # Falls der alte Code noch auf eine Eingabe wartet, bekommt er das Abbruch-Signal
        input_queue.put("___RESTART_SIGNAL___")
        
        # Warteschlangen leeren
        while not output_queue.empty():
            output_queue.get()
        while not input_queue.empty():
            input_queue.get()
            
        # Textfeld und Listenfeld leeren
        self.text_area.config(state=tk.NORMAL)
        self.text_area.delete(1.0, tk.END)
        self.text_area.config(state=tk.DISABLED)
        
        self.list_area.config(state=tk.NORMAL)
        self.list_area.delete(1.0, tk.END)
        self.list_area.config(state=tk.DISABLED)
        
        # Alte Bilder löschen
        for widget in self.image_frame.winfo_children():
            widget.destroy()
        loaded_images.clear()
        
        # Neuen Durchlauf starten
        self.start_code_thread()

    def display_images(self, urls):
        """Lädt die Bilder von den URLs herunter und zeigt sie nebeneinander an."""
        self.append_text("Loading images...\n")
        self.root.update() # Fenster kurz aktualisieren, damit der Text sofort sichtbar ist
        
        row = 0
        col = 0
        for url in urls:
            try:
                # Bilddaten aus dem Internet abrufen
                response = requests.get(url)
                img_data = Image.open(BytesIO(response.content))
                
                # Bild proportional auf eine Höhe von 220 Pixeln verkleinern
                img_data.thumbnail((250, 220))
                photo = ImageTk.PhotoImage(img_data)
                loaded_images.append(photo) # Referenz speichern
                
                # Bild in einem Label im unteren Bereich platzieren
                lbl = tk.Label(self.image_frame, image=photo, bg="#f0f0f0", bd=2, relief="groove")
                lbl.grid(row=row, column=col, padx=10, pady=10)
                
                # Immer 3 Bilder nebeneinander anordnen, danach neue Zeile
                col += 1
                if col >= 3:
                    col = 0
                    row += 1
            except Exception as e:
                self.append_text(f"Could not load image: {e}\n")

    def append_text(self, text):
        """Fügt neuen Text in das linke Textfeld ein und scrollt automatisch nach unten."""
        self.text_area.config(state=tk.NORMAL)
        self.text_area.insert(tk.END, text + "\n")
        self.text_area.see(tk.END)
        self.text_area.config(state=tk.DISABLED)

    def display_list(self, items):
        """Zeigt Listen übersichtlich untereinander im rechten Fensterteil an."""
        self.list_area.config(state=tk.NORMAL)
        self.list_area.insert(tk.END, f"Entries ({len(items)}):\n")
        self.list_area.insert(tk.END, "-" * 24 + "\n")
        if items:
            for entry in items:
                self.list_area.insert(tk.END, f"• {entry}\n")
        else:
            self.list_area.insert(tk.END, "(empty)\n")
        self.list_area.insert(tk.END, "\n")
        self.list_area.see(tk.END)
        self.list_area.config(state=tk.DISABLED)

    def check_queue(self):
        """Prüft alle 100 Millisekunden, ob dein Code etwas an die GUI geschickt hat."""
        while not output_queue.empty():
            msg_type, content = output_queue.get()
            
            if msg_type == "TEXT":
                self.append_text(content)
            elif msg_type == "LIST":
                self.display_list(content)
            elif msg_type == "ENABLE_INPUT":
                self.entry.config(state=tk.NORMAL)
                self.send_button.config(state=tk.NORMAL)
                self.entry.focus() # Cursor automatisch ins Eingabefeld setzen
            elif msg_type == "IMAGES":
                self.display_images(content)
                
        # Diese Funktion ruft sich selbst immer wieder auf
        self.root.after(100, self.check_queue)

# Hauptprogramm starten
if __name__ == "__main__":
    root = tk.Tk()
    app = DogAppGUI(root)
    root.mainloop()