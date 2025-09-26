import tkinter as tk
import random

# --- Game State ---
game_state = "outside"  # outside, eaten, stomach, digested
acid_level = 0
acid_speed = 0
player_dead = False

# --- Main Window ---
root = tk.Tk()
root.title("Get Eaten by a Kitty Cat")
root.attributes("-fullscreen", True)
WIDTH = root.winfo_screenwidth()
HEIGHT = root.winfo_screenheight()

canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="skyblue")
canvas.pack()

# --- Background Clouds ---
for i in range(15):
    x = random.randint(0, WIDTH - 200)
    y = random.randint(20, 150)
    canvas.create_oval(x, y, x + 150, y + 80, fill="white", outline="")

# --- Table ---
table_top = HEIGHT - 150
table = canvas.create_rectangle(WIDTH // 4, table_top, 3 * WIDTH // 4, table_top + 60, fill="saddlebrown")

# --- Stairs ---
stairs = []
for i in range(7):
    step = canvas.create_rectangle(WIDTH // 4 - 40, table_top + 60 - i * 20,
                                   WIDTH // 4, table_top + 80 - i * 20, fill="gray")
    stairs.append(step)

# --- Kitty Cat Model ---
kitty_body = canvas.create_oval(WIDTH // 2 - 120, table_top - 140, WIDTH // 2 + 120, table_top, fill="orange")
kitty_head = canvas.create_oval(WIDTH // 2 - 90, table_top - 250, WIDTH // 2 + 90, table_top - 110, fill="orange")
kitty_ear1 = canvas.create_polygon(WIDTH // 2 - 70, table_top - 230, WIDTH // 2 - 40, table_top - 300,
                                   WIDTH // 2 - 10, table_top - 230, fill="orange")
kitty_ear2 = canvas.create_polygon(WIDTH // 2 + 70, table_top - 230, WIDTH // 2 + 40, table_top - 300,
                                   WIDTH // 2 + 10, table_top - 230, fill="orange")
kitty_tail = canvas.create_line(WIDTH // 2 + 100, table_top - 60, WIDTH // 2 + 180, table_top - 80,
                                WIDTH // 2 + 220, table_top - 40, smooth=True, width=30, fill="orange")
kitty_eye1 = canvas.create_oval(WIDTH // 2 - 50, table_top - 210, WIDTH // 2 - 20, table_top - 180, fill="white")
kitty_eye2 = canvas.create_oval(WIDTH // 2 + 20, table_top - 210, WIDTH // 2 + 50, table_top - 180, fill="white")
kitty_pupil1 = canvas.create_oval(WIDTH // 2 - 38, table_top - 198, WIDTH // 2 - 32, table_top - 192, fill="black")
kitty_pupil2 = canvas.create_oval(WIDTH // 2 + 32, table_top - 198, WIDTH // 2 + 38, table_top - 192, fill="black")
kitty_mouth = canvas.create_line(WIDTH // 2 - 20, table_top - 150, WIDTH // 2 + 20, table_top - 150,
                                 width=4, fill="black")

# --- Player ---
player = canvas.create_rectangle(100, table_top + 20, 140, table_top + 60, fill="blue")

# --- Movement ---
def move_player(event):
    if game_state not in ["outside", "stomach"]:
        return
    dx = dy = 0
    if event.keysym == "Up": dy = -20
    elif event.keysym == "Down": dy = 20
    elif event.keysym == "Left": dx = -20
    elif event.keysym == "Right": dx = 20
    canvas.move(player, dx, dy)
    if game_state == "outside": check_collision()

def check_collision():
    global game_state
    px1, py1, px2, py2 = canvas.coords(player)
    hx1, hy1, hx2, hy2 = canvas.coords(kitty_head)
    if px2 > hx1 and px1 < hx2 and py2 > hy1 and py1 < hy2:
        kitty_eat()

def kitty_eat():
    global game_state
    game_state = "eaten"
    canvas.delete(kitty_mouth)
    canvas.create_oval(WIDTH//2 - 30, table_top - 160, WIDTH//2 + 30, table_top - 110, fill="black")
    root.after(1000, show_black)

def show_black():
    canvas.delete("all")
    canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="black")
    root.after(1500, inside_stomach)

def inside_stomach():
    global game_state, acid_level, acid_speed
    game_state = "stomach"
    acid_level = HEIGHT
    acid_speed = HEIGHT / (20 * 10)  # 20s for acid

    canvas.delete("all")
    canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="darkred")
    # Organic walls
    for i in range(100):
        x = random.randint(0, WIDTH-200)
        y = random.randint(0, HEIGHT-200)
        w = random.randint(80, 200)
        h = random.randint(60, 160)
        canvas.create_oval(x, y, x+w, y+h, fill="red", outline="pink")
    # Player respawn
    canvas.coords(player, WIDTH//2-20, HEIGHT-100, WIDTH//2+20, HEIGHT-60)
    canvas.addtag_withtag("player", player)
    canvas.bind("<Motion>", mouse_check)
    update_acid()

def update_acid():
    global acid_level, game_state, player_dead
    if game_state != "stomach" or player_dead: return
    canvas.delete("acid")
    acid_level -= acid_speed
    if acid_level < 0: acid_level = 0
    canvas.create_rectangle(0, acid_level, WIDTH, HEIGHT, fill="green", outline="darkgreen", tags="acid")
    px1, py1, px2, py2 = canvas.coords(player)
    if py2 >= acid_level:
        player_die()
        return
    root.after(100, update_acid)

def mouse_check(event):
    if game_state != "stomach": return
    if event.y >= acid_level:
        player_die()

def player_die():
    global player_dead, game_state
    player_dead = True
    game_state = "digested"
    canvas.create_text(WIDTH//2, HEIGHT//2, text="You are being digested!",
                       fill="white", font=("Arial", 36))
    root.after(3000, show_black_final)

def show_black_final():
    canvas.delete("all")
    canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="black")
    root.after(1500, show_credits)

def show_credits():
    canvas.delete("all")
    canvas.create_rectangle(0, 0, WIDTH, HEIGHT, fill="black")
    credits = [
        "GET EATEN BY A KITTY CAT",
        "",
        "Game Design: You",
        "Code: Python + Tkinter",
        "Art: Shapes & imagination",
        "Special Thanks: Kitty",
        "",
        "THE END"
    ]
    y = HEIGHT
    def scroll():
        nonlocal y
        canvas.delete("credits")
        y -= 2
        for i, line in enumerate(credits):
            canvas.create_text(WIDTH//2, y + i*60, text=line, fill="white",
                               font=("Arial", 36), tags="credits")
        if y + len(credits)*60 > 0:
            root.after(50, scroll)
        else:
            thank_screen()
    scroll()

def thank_screen():
    canvas.delete("all")
    canvas.create_text(WIDTH//2, HEIGHT//2, text="Thank you for playing!", fill="white", font=("Arial", 48))
    root.after(3000, root.destroy)

# --- Bind Keys ---
root.bind("<KeyPress>", move_player)

root.mainloop()
