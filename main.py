import tkinter as tk
from tkinter import messagebox
import game_state as gs 
from ui_controls import LoadImage, update_display, deal_new_game, determine_round_winner, reset_coins, switch_page, load_and_display_profile_image, select_profile_image

root = tk.Tk()
root.title("Poker Game")
root.geometry(f"{gs.WINDOW_WIDTH}x{gs.WINDOW_HEIGHT}") 
root.resizable(True, True)

gs.bet_input_var = tk.StringVar(value="0")
gs.root = root

gs.menu_frame = tk.Frame(root, width=gs.WINDOW_WIDTH, height=gs.WINDOW_HEIGHT, bg="#f5f5dc")
gs.game_frame = tk.Frame(root, width=gs.WINDOW_WIDTH, height=gs.WINDOW_HEIGHT, bg="#000000")
gs.customize_frame = tk.Frame(root, width=gs.WINDOW_WIDTH, height=gs.WINDOW_HEIGHT, bg="#f5f5dc") 
gs.menu_frame.pack_propagate(False)
gs.game_frame.pack_propagate(False)
gs.customize_frame.pack_propagate(False)

def create_menu_ui():
    menu_bg_frame = tk.Frame(gs.menu_frame, width=gs.WINDOW_WIDTH, height=gs.WINDOW_HEIGHT, bg="#e9e2d3")
    menu_bg_frame.pack(fill="both", expand=True)

    card_frame = tk.Frame(menu_bg_frame, width=450, height=350, bg="#fcfcfc", bd=5, relief="raised", highlightbackground="black", highlightthickness=2)
    card_frame.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
    card_frame.pack_propagate(False)

    tk.Label(card_frame, text="POKER", font=('Arial', 56, 'bold'), fg="#32CD32", bg="#fcfcfc", bd=0) \
        .pack(pady=(40, 20))

    btn_play = tk.Button(card_frame, text="PLAY", font=('Arial', 20, 'bold'), bg="#FFD700", fg="black", 
                         width=15, relief="raised", bd=4, command=lambda: switch_page("GAME"))
    btn_play.pack(pady=5)

    btn_customize = tk.Button(card_frame, text="CUSTOMIZE", font=('Arial', 20, 'bold'), bg="#FF69B4", fg="black", 
                              width=15, relief="raised", bd=4, command=lambda: switch_page("CUSTOMIZE"))
    btn_customize.pack(pady=5)

    btn_exit = tk.Button(card_frame, text="EXIT", font=('Arial', 20, 'bold'), bg="#808080", fg="black", 
                         width=15, relief="raised", bd=4, command=root.quit)
    btn_exit.pack(pady=5)

create_menu_ui() 

def create_customize_ui():
    customize_canvas = tk.Canvas(gs.customize_frame, width=gs.WINDOW_WIDTH, height=gs.WINDOW_HEIGHT, bg="#e9e2d3", highlightthickness=0)
    customize_canvas.pack()

    customize_canvas.create_text(gs.WINDOW_WIDTH // 2, 50, text="CUSTOMIZE", font=('Arial', 56, 'bold'), fill="#FF69B4")
    
    btn_back_to_menu_customize = tk.Button(gs.customize_frame, text="Kembali ke Menu", font=('Arial', 12), command=lambda: switch_page("MENU"))
    btn_back_to_menu_customize.place(x=10, y=10)

    p1_y_center = gs.WINDOW_HEIGHT // 2 + 100
    p1_x_name = gs.WINDOW_WIDTH // 2 + 150
    p1_x_img = gs.WINDOW_WIDTH // 2 - 200

    customize_canvas.create_text(p1_x_name, p1_y_center - 80, 
                                 text="PLAYER 1", font=('Arial', 40, 'bold'), fill="#32CD32")
    
    gs.p1_image_label = tk.Label(gs.customize_frame, text="ADD IMAGE", width=100, height=100, bg="lightblue", bd=2, relief="sunken")
    gs.p1_image_label.place(x=p1_x_img, y=p1_y_center - 50, anchor=tk.W)
    gs.p1_image_label.bind("<Button-1>", lambda e: select_profile_image("P1"))
    
    gs.p1_name_entry = tk.Entry(gs.customize_frame, font=('Arial', 20), width=15)
    gs.p1_name_entry.place(x=p1_x_name, y=p1_y_center - 20, anchor=tk.CENTER)
    
    btn_save_p1 = tk.Button(gs.customize_frame, text="Save P1 Name", font=('Arial', 14), command=lambda: gs.player_names.update({"P1": gs.p1_name_entry.get()}))
    btn_save_p1.place(x=p1_x_name, y=p1_y_center + 40, anchor=tk.CENTER)

    p2_y_center = gs.WINDOW_HEIGHT // 2 - 100
    p2_x_name = gs.WINDOW_WIDTH // 2 + 150
    p2_x_img = gs.WINDOW_WIDTH // 2 - 200
    
    customize_canvas.create_text(p2_x_name, p2_y_center - 80, 
                                 text="PLAYER 2", font=('Arial', 40, 'bold'), fill="#32CD32")
    
    gs.p2_image_label = tk.Label(gs.customize_frame, text="ADD IMAGE", width=100, height=100, bg="lightblue", bd=2, relief="sunken")
    gs.p2_image_label.place(x=p2_x_img, y=p2_y_center - 50, anchor=tk.W)
    gs.p2_image_label.bind("<Button-1>", lambda e: select_profile_image("P2"))
    
    gs.p2_name_entry = tk.Entry(gs.customize_frame, font=('Arial', 20), width=15)
    gs.p2_name_entry.place(x=p2_x_name, y=p2_y_center - 20, anchor=tk.CENTER)

    btn_save_p2 = tk.Button(gs.customize_frame, text="Save P2 Name", font=('Arial', 14), command=lambda: gs.player_names.update({"P2": gs.p2_name_entry.get()}))
    btn_save_p2.place(x=p2_x_name, y=p2_y_center + 40, anchor=tk.CENTER)

create_customize_ui()

def create_game_ui():
    gs.canvas = tk.Canvas(gs.game_frame, width=gs.WINDOW_WIDTH, height=gs.WINDOW_HEIGHT, bg="#008000", highlightthickness=0)
    gs.canvas.pack()

    btn_back_to_menu_game = tk.Button(gs.game_frame, text="Menu", command=lambda: switch_page("MENU"))
    btn_back_to_menu_game.place(x=10, y=10)

    gs.status_bet = tk.Label(gs.canvas, text="", font=('Arial', 14, 'bold'), fg='white', bg="#008000")
    gs.canvas.create_window(0, 0, window=gs.status_bet, tags="status_label")

    gs.entry_bet = tk.Entry(gs.canvas, textvariable=gs.bet_input_var, font=('Arial', 16), width=8, justify='center', state=tk.DISABLED)
    gs.canvas.create_window(0, 0, window=gs.entry_bet, tags="bet_entry")

    gs.btn_action = tk.Button(gs.canvas, text="Play/Run", font=('Arial', 18, 'bold'), bg="#cccccc", fg="black", 
                              width=12, height=1, relief="raised", bd=4)
    gs.canvas.create_window(0, 0, window=gs.btn_action)

    gs.btn_determine_winner = tk.Button(root, text="Tentukan Pemenang", command=determine_round_winner, 
                                     font=('Arial', 14, 'bold'), width=20, height=2, bg='maroon', fg='white')
    gs.btn_determine_winner.place_forget()

create_game_ui() 

load_and_display_profile_image("P1", gs.DEFAULT_P1_IMAGE_PATH)
load_and_display_profile_image("P2", gs.DEFAULT_P2_IMAGE_PATH)

LoadImage().load_trash_image()
LoadImage().load_flag_image()

switch_page("MENU")

root.mainloop()