import tkinter as tk
import tkinter.font as font
from Gesture_Controller import gest_control
from eye import eye_move
from samvk import vk_keyboard
from PIL import Image, ImageTk
from Proton import proton_chat
import sys

class ModernMenu:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Gesture Controller")
        self.root.geometry('1100x750')
        self.root.configure(bg='#1a73e8')
        
        # Colors
        self.bg_color = '#1a73e8'
        self.card_bg = 'white'
        self.text_color = 'white'
        self.card_text = '#333333'
        
        # Canvas for background and drawing lines
        self.canvas = tk.Canvas(self.root, width=1100, height=750, bg=self.bg_color, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        
        self.setup_ui()

    def draw_dotted_line(self, x1, y1, x2, y2):
        # Draw dotted line from card to center bottom
        self.canvas.create_line(x1, y1, x2, y2, fill="white", dash=(5, 5), width=2)

    def create_card(self, x, y, title, icon_path, command):
        # Card dimensions
        w, h = 200, 220
        
        # Create a container frame for the card to handle clicks and hover
        card_frame = tk.Frame(self.canvas, bg=self.card_bg, padx=10, pady=10, cursor="hand2")
        
        # Load and resize icon
        try:
            img = Image.open(icon_path)
            img = img.resize((100, 100), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            label_img = tk.Label(card_frame, image=photo, bg=self.card_bg)
            label_img.image = photo # Keep reference
            label_img.pack(pady=(15, 10))
        except:
            label_img = tk.Label(card_frame, text="[Icon]", bg=self.card_bg, font=("Helvetica", 14))
            label_img.pack(pady=(15, 10))

        label_text = tk.Label(card_frame, text=title, bg=self.card_bg, fg=self.card_text, font=("Helvetica", 14, "bold"))
        label_text.pack(pady=(5, 15))

        # Place card on canvas
        self.canvas.create_window(x, y, window=card_frame, width=w, height=h)
        
        # Draw line to bottom center
        self.draw_dotted_line(x, y + h//2, 550, 700)
        
        # Bind clicks
        card_frame.bind("<Button-1>", lambda e: command())
        label_img.bind("<Button-1>", lambda e: command())
        label_text.bind("<Button-1>", lambda e: command())
        
        # Hover effects
        def on_enter(e): card_frame.configure(bg='#f0f0f0'); label_img.configure(bg='#f0f0f0'); label_text.configure(bg='#f0f0f0')
        def on_leave(e): card_frame.configure(bg=self.card_bg); label_img.configure(bg=self.card_bg); label_text.configure(bg=self.card_bg)
        
        card_frame.bind("<Enter>", on_enter)
        card_frame.bind("<Leave>", on_leave)

    def setup_ui(self):
        # Header text
        self.canvas.create_text(550, 80, text="Welcome to", fill="white", font=("Helvetica", 18))
        self.canvas.create_text(550, 130, text="AI GESTURE CONTROLLER", fill="white", font=("Helvetica", 42, "bold"))
        self.canvas.create_text(550, 190, text="Use one of the options below to navigate", fill="white", font=("Helvetica", 14))
        
        # Draw the "central point" at the bottom
        self.canvas.create_oval(545, 695, 555, 705, fill="white", outline="white")
        self.canvas.create_line(550, 705, 550, 750, fill="white", dash=(5, 5), width=2)

        # Create 4 Cards
        # 1. VoiceBot
        self.create_card(200, 400, "VOICE BOT", 'icons/bot.png', proton_chat)
        
        # 2. Keyboard
        self.create_card(433, 400, "KEYBOARD", 'icons/keyboard.png', vk_keyboard)
        
        # 3. Gesture (Mouse)
        self.create_card(666, 400, "GESTURE", 'icons/hand.png', gest_control)
        
        # 4. Eye Control
        self.create_card(900, 400, "EYE CONTROL", 'icons/eye.jpeg', eye_move)

        # Exit button at top right
        exit_btn = tk.Button(self.root, text="✕", font=("Helvetica", 14, "bold"), 
                             bg="#ff4b2b", fg="white", bd=0, padx=10, pady=5, 
                             command=self.root.quit, cursor="hand2")
        self.canvas.create_window(1060, 40, window=exit_btn)

if __name__ == "__main__":
    root = tk.Tk()
    app = ModernMenu(root)
    # Set icon if exists
    try:
        root.iconphoto(False, tk.PhotoImage(file='mn.png'))
    except:
        pass
    root.mainloop()