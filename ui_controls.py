import tkinter as tk
from tkinter import messagebox, filedialog
import game_state as gs 
from game_logic import get_hand_rank, get_hand_name, create_deck, deal_card, get_card_color, toggle_card_selection, execute_draw
from PIL import Image, ImageTk 

def switch_page(page_name):
    for frame in [gs.menu_frame, gs.game_frame, gs.customize_frame]: 
        if frame: frame.pack_forget()
    if page_name == "MENU" and not gs.FLAG_photo_image:
        LoadImage().load_flag_image()
    if page_name == "MENU" and not gs.trash_photo_image:
        LoadImage().load_trash_image()
    gs.current_page = page_name

    if page_name == "MENU":
        if gs.menu_frame: gs.menu_frame.pack(fill="both", expand=True)
        if gs.btn_determine_winner: gs.btn_determine_winner.place_forget()
    elif page_name == "GAME":
        if gs.game_frame: gs.game_frame.pack(fill="both", expand=True)
        if not gs.background_photo_image:
            load_background_image()
        if gs.game_state != "ANTE": 
              reset_coins()
        update_display() 
    elif page_name == "CUSTOMIZE":
        if gs.customize_frame: gs.customize_frame.pack(fill="both", expand=True)
        if gs.btn_determine_winner: gs.btn_determine_winner.place_forget() 
    
        if gs.p1_name_entry: gs.p1_name_entry.delete(0, tk.END); gs.p1_name_entry.insert(0, gs.player_names["P1"])
        if gs.p2_name_entry: gs.p2_name_entry.delete(0, tk.END); gs.p2_name_entry.insert(0, gs.player_names["P2"])
        
        load_and_display_profile_image("P1", gs.player_profile_image_paths["P1"])
        load_and_display_profile_image("P2", gs.player_profile_image_paths["P2"])

def load_background_image():
    if not gs.root:
        print("Root window not initialized. Cannot set geometry.")
        return
        
    if not gs.canvas:
        print("Canvas not initialized for background image.")

    try:
        original_image = Image.open(gs.background_image_path)
        rotated_image = original_image.rotate(90, expand=True)
        resized_image = rotated_image.resize((1550,800), Image.Resampling.LANCZOS)
        img_width, img_height = resized_image.size
        gs.WINDOW_WIDTH = img_width
        gs.WINDOW_HEIGHT = img_height
        gs.root.geometry(f"{gs.WINDOW_WIDTH}x{gs.WINDOW_HEIGHT}")
        if gs.canvas:
            final_image = rotated_image.resize((gs.WINDOW_WIDTH, gs.WINDOW_HEIGHT), Image.Resampling.LANCZOS)
            gs.background_photo_image = ImageTk.PhotoImage(final_image)
            gs.canvas.delete("background_image")
            gs.canvas.config(width=gs.WINDOW_WIDTH, height=gs.WINDOW_HEIGHT) 
            gs.canvas.create_image(gs.WINDOW_WIDTH // 2, gs.WINDOW_HEIGHT // 2, image=gs.background_photo_image, tags="background_image")
            gs.canvas.tag_lower("background_image")
        
    except FileNotFoundError:
        print(f"Error: Background image not found at {gs.background_image_path}")
        messagebox.showerror("Error", "File gambar background tidak ditemukan!")
        gs.background_photo_image = None
    except Exception as e:
        print(f"Error loading background image: {e}")
        messagebox.showerror("Error", f"Gagal memuat gambar background: {e}")
        gs.background_photo_image = None

def draw_hand(player_id, hand, is_face_up=True):
    if gs.current_page != "GAME" or not gs.canvas: return

    y_pos = gs.PLAYER_HAND_Y[0] if player_id == "P2" else gs.PLAYER_HAND_Y[1]
    
    if player_id == "P2": y_pos = 200 
    if player_id == "P1": y_pos = gs.WINDOW_HEIGHT - 320 
    
    start_x = gs.WINDOW_WIDTH // 2 - (len(hand) * (gs.CARD_WIDTH + gs.CARD_SPACING) - gs.CARD_SPACING) // 2
    gs.canvas.delete(f"{player_id}_card") 
    
    is_current_player_draw_turn = (player_id == "P1" and gs.game_state == "P1_DRAW") or \
                                  (player_id == "P2" and gs.game_state == "P2_DRAW")
    
    for i, card in enumerate(hand):
        x1 = start_x + i * (gs.CARD_WIDTH + gs.CARD_SPACING)
        y1 = y_pos
        x2 = x1 + gs.CARD_WIDTH
        y2 = y1 + gs.CARD_HEIGHT
        
        outline_color = "red" if gs.selected_cards[player_id][i] else "black"
        outline_width = 4 if gs.selected_cards[player_id][i] else 2
        
        if is_face_up or gs.game_state in ["P1_DRAW", "P2_DRAW", "SHOWDOWN"]: 
            gs.canvas.create_rectangle(x1, y1, x2, y2, fill="white", outline=outline_color, width=outline_width, tags=(f"{player_id}_card", f"{player_id}_card_{i}"))
            rank = card[0] if card[0] != 'T' else '10'
            color = get_card_color(card)
        
            gs.canvas.create_text(x1 + gs.CARD_WIDTH // 2, y1 + gs.CARD_HEIGHT // 2, text=rank, font=('Arial', 28, 'bold'), fill=color, tags=(f"{player_id}_card", f"{player_id}_card_{i}"))
            suit_symbol = {'H':'♥', 'D':'♦', 'C':'♣', 'S':'♠'}.get(card[-1], '')
            
            gs.canvas.create_text(x1 + gs.CARD_WIDTH // 2, y1 + gs.CARD_HEIGHT - 20, text=suit_symbol, font=('Arial', 18), fill=color, tags=(f"{player_id}_card", f"{player_id}_card_{i}"))
        else:
            gs.canvas.create_rectangle(x1, y1, x2, y2, fill="darkblue", outline="white", width=2, tags=f"{player_id}_card")
            gs.canvas.create_text(x1 + gs.CARD_WIDTH // 2, y1 + gs.CARD_HEIGHT // 2, text="P", font=('Arial', 28, 'bold'), fill="white", tags=f"{player_id}_card")
        
        if is_current_player_draw_turn:
            gs.canvas.tag_bind(f"{player_id}_card_{i}", "<Button-1>", lambda event, idx=i, p_id=player_id: toggle_card_selection(p_id, idx, update_display))
        else:
             gs.canvas.tag_unbind(f"{player_id}_card_{i}", "<Button-1>")

def load_and_display_profile_image(player_id, image_path):
    final_image_path = image_path
    if not image_path:
        if player_id == "P1":
            final_image_path = gs.DEFAULT_P1_IMAGE_PATH
        elif player_id == "P2":
            final_image_path = gs.DEFAULT_P2_IMAGE_PATH

    try:
        original_image = Image.open(final_image_path)
        resized_image = original_image.resize((100, 100), Image.Resampling.LANCZOS) 
        photo_image = ImageTk.PhotoImage(resized_image)
        
        gs.player_profile_images[player_id] = photo_image
        gs.player_profile_image_paths[player_id] = final_image_path

        if player_id == "P1" and gs.p1_image_label:
            gs.p1_image_label.config(image=photo_image, text="")
            gs.p1_image_label.image = photo_image 
        elif player_id == "P2" and gs.p2_image_label:
            gs.p2_image_label.config(image=photo_image, text="")
            gs.p2_image_label.image = photo_image 
            
    except Exception as e:
        print(f"Error loading image for {player_id} from {final_image_path}: {e}")
        if player_id == "P1" and gs.p1_image_label:
            gs.p1_image_label.config(image="", text="Gagal memuat gambar P1")
            gs.p1_image_label.image = None
        elif player_id == "P2" and gs.p2_image_label:
            gs.p2_image_label.config(image="", text="Gagal memuat gambar P2")
            gs.p2_image_label.image = None

def select_profile_image(player_id):
    file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.jpg *.jpeg *.png *.gif")])
    if file_path:
        load_and_display_profile_image(player_id, file_path)
    else:
        if player_id == "P1":
            load_and_display_profile_image("P1", gs.DEFAULT_P1_IMAGE_PATH)
        elif player_id == "P2":
            load_and_display_profile_image("P2", gs.DEFAULT_P2_IMAGE_PATH)

class LoadImage:
    def __init__(self, size=(40, 40)):
        self.target_size = size

    def _process_image(self, image_path):
        original_image = Image.open(image_path)
        resized_image = original_image.resize(self.target_size, Image.Resampling.LANCZOS)
        return ImageTk.PhotoImage(resized_image)

    def load_trash_image(self):
        try:
            photo_image = self._process_image(gs.trash_image_path)
            gs.trash_photo_image = photo_image
        except Exception as e:
            print(f"Error loading trash can image from {gs.trash_image_path}: {e}")
            gs.trash_photo_image = None 

    def load_flag_image(self):
        try:
            photo_image = self._process_image(gs.FLAG_IMAGE_PATH)
            gs.FLAG_photo_image = photo_image
        except Exception as e:
            print(f"Error loading flag image from {gs.FLAG_IMAGE_PATH}: {e}")
            gs.FLAG_photo_image = None

def update_display():
    if gs.current_page != "GAME" or not gs.canvas: return

    gs.canvas.delete("labels")
    gs.canvas.delete("player_info")
    gs.canvas.delete("pot_label")
    gs.canvas.delete("profile_frames")
    gs.canvas.delete("flag_icon")
    gs.canvas.delete("trash_icon")

    profile_box_width = 120
    profile_box_height = 200

    p1_box_x = gs.WINDOW_WIDTH - profile_box_width - 30
    p1_box_y = 300
    
    gs.canvas.create_rectangle(p1_box_x, p1_box_y, p1_box_x + profile_box_width, p1_box_y + profile_box_height,
                               fill="#A31C1A", outline="#000000", width=3, tags="profile_frames")
    
    if gs.player_profile_images["P1"]:
        gs.canvas.create_image(p1_box_x + profile_box_width - 10, p1_box_y + profile_box_height - 70, 
                               anchor=tk.SE, image=gs.player_profile_images["P1"], tags="profile_frames")
    
    gs.canvas.create_text(p1_box_x + 23, p1_box_y + 15, text=gs.player_names["P1"], anchor=tk.W, 
                          font=('Arial', 14, 'bold'), fill="white", tags="profile_frames")
    
    gs.canvas.create_text(p1_box_x + 30, p1_box_y + 140, text=f"Koin: {gs.player_coins['P1']}", anchor=tk.W, 
                          font=('Arial', 10), fill="white", tags="profile_frames")

    p2_box_x = 30
    p2_box_y = 300
    
    gs.canvas.create_rectangle(p2_box_x, p2_box_y, p2_box_x + profile_box_width, p2_box_y + profile_box_height,
                               fill="#A31C1A", outline="#000000", width=3, tags="profile_frames")
    
    if gs.player_profile_images["P2"]:
        gs.canvas.create_image(p2_box_x + 10, p2_box_y + 30, anchor=tk.NW, image=gs.player_profile_images["P2"], tags="profile_frames")
    
    gs.canvas.create_text(p2_box_x + 98, p2_box_y + 15, text=gs.player_names["P2"], anchor=tk.E, 
                          font=('Arial', 14, 'bold'), fill="white", tags="profile_frames")
                          
    gs.canvas.create_text(p2_box_x + 85, p2_box_y + 140, text=f"Koin: {gs.player_coins['P2']}", anchor=tk.E, 
                          font=('Arial', 10), fill="white", tags="profile_frames")
    
    gs.canvas.create_rectangle(gs.WINDOW_WIDTH / 2 - 40, 100, gs.WINDOW_WIDTH / 2 + 40, 150, 
                               fill="#FFD700", outline="black", tags="pot_icon")
    gs.canvas.create_text(gs.WINDOW_WIDTH // 2, 125, text="POT", font=('Arial', 18, 'bold'), tags="pot_icon")
    gs.canvas.create_text(gs.WINDOW_WIDTH // 2, 175, text=f"Total: {gs.pot_coins}", 
                          font=('Arial', 16, 'bold'), fill="yellow", tags="pot_label")

    is_showdown = (gs.game_state == "SHOWDOWN") or \
                  (gs.game_state == "P1_DRAW" and gs.player_turn == "P1") or \
                  (gs.game_state == "P2_DRAW" and gs.player_turn == "P2") 
    
    if gs.player_hands["P1"]:
        draw_hand("P1", gs.player_hands["P1"], is_face_up=True)
        draw_hand("P2", gs.player_hands["P2"], is_face_up=(gs.game_state == "SHOWDOWN")) 
    else:
        draw_hand("P1", [], is_face_up=False)
        draw_hand("P2", [], is_face_up=False)

    gs.btn_action.place_forget()
    gs.entry_bet.place_forget()
    gs.status_bet.place_forget()
    if gs.btn_determine_winner: gs.btn_determine_winner.place_forget()
    gs.canvas.delete("action_box")

    if gs.game_state == "ANTE":
        gs.btn_action.config(text="Play/Run", state=tk.NORMAL, command=deal_new_game, bg="#cccccc")
        gs.btn_action.place(x=gs.WINDOW_WIDTH // 2, y=gs.WINDOW_HEIGHT // 2, anchor=tk.CENTER, width=150, height=50)
        
    elif gs.game_state == "P1_BET" or gs.game_state == "P2_BET":
        current_player_id = "P1" if gs.game_state == "P1_BET" else "P2"
        
        gs.btn_action.config(text=f"Call/Bet", state=tk.NORMAL, command=lambda: handle_bet_call("BET"), bg='white', fg='black')
        gs.entry_bet.config(state=tk.NORMAL)
        gs.status_bet.config(text=f"Taruhan: {gs.current_bet}", fg='yellow')
        gs.status_bet.place(x=gs.WINDOW_WIDTH // 2, y=gs.WINDOW_HEIGHT // 2, anchor=tk.CENTER)

        if current_player_id == "P1": 
            bet_x = gs.WINDOW_WIDTH / 2 + 270
            bet_y = gs.WINDOW_HEIGHT - 100
            
            gs.canvas.create_rectangle(bet_x, bet_y - 20, bet_x + 180, bet_y + 20, fill="white", outline="black", tags="action_box")
            gs.canvas.create_text(bet_x + 90, bet_y + 1, text="Call/Bet", fill="black", font=('Arial', 14, 'bold'), tags="action_box")
            
            gs.btn_action.config(width=6, height=1)
            gs.btn_action.place(x=bet_x + 10, y=bet_y, anchor=tk.CENTER) 
            
            gs.entry_bet.place(x=bet_x + 100, y=bet_y, width=80, height=35, anchor=tk.CENTER)
        
            if gs.FLAG_photo_image:
                flag_x = p1_box_x + profile_box_width - 90
                flag_y = p1_box_y + profile_box_height - 30
                gs.canvas.create_image(flag_x, flag_y, image=gs.FLAG_photo_image, tags="flag_icon")
                gs.canvas.tag_bind("flag_icon", "<Button-1>", lambda event: handle_bet_call("FOLD"))
            else:
                gs.canvas.create_text(flag_x, flag_y, text="FOLD", font=('Arial', 14, 'bold'), fill="red", tags="flag_icon")
                gs.canvas.tag_bind("flag_icon", "<Button-1>", lambda event: handle_bet_call("FOLD"))

        else: 
            bet_x = gs.WINDOW_WIDTH / 2 - 400
            bet_y = gs.WINDOW_HEIGHT - 100
            
            gs.canvas.create_rectangle(bet_x, bet_y - 20, bet_x + 180, bet_y + 20, fill="white", outline="black", tags="action_box")
            gs.canvas.create_text(bet_x + 90, bet_y + 1, text="Call/Bet", fill="black", font=('Arial', 14, 'bold'), angle=180, tags="action_box")

            gs.btn_action.config(width=6, height=1)
            gs.btn_action.place(x=bet_x + 10, y=bet_y, anchor=tk.CENTER) 
            
            gs.entry_bet.place(x=bet_x + 100, y=bet_y, width=80, height=35, anchor=tk.CENTER)
            
            if gs.FLAG_photo_image:
                flag_x = p2_box_x + 30
                flag_y = p2_box_y + 170
                gs.canvas.create_image(flag_x, flag_y, image=gs.FLAG_photo_image, tags="flag_icon")
                gs.canvas.tag_bind("flag_icon", "<Button-1>", lambda event: handle_bet_call("FOLD"))
            else:
                gs.canvas.create_text(bet_x + 250, bet_y, text="FOLD", font=('Arial', 14, 'bold'), fill="red", tags="flag_icon")
                gs.canvas.tag_bind("flag_icon", "<Button-1>", lambda event: handle_bet_call("FOLD"))

    elif gs.game_state == "P1_DRAW" or gs.game_state == "P2_DRAW":
        current_player_id = "P1" if gs.game_state == "P1_DRAW" else "P2"
        
        gs.entry_bet.place_forget()
        gs.status_bet.config(text=f"Giliran {gs.player_names[current_player_id]}. Klik kartu untuk diganti.", fg='yellow')
        gs.status_bet.place(x=gs.WINDOW_WIDTH // 2, y=gs.WINDOW_HEIGHT // 2, anchor=tk.CENTER)
        
        if current_player_id == "P1":
            if gs.trash_photo_image:
                trash_x = p1_box_x + profile_box_width -30
                trash_y = p1_box_y + profile_box_height - 30
                gs.canvas.create_image(trash_x, trash_y, image=gs.trash_photo_image, tags="trash_icon")
                gs.canvas.tag_bind("trash_icon", "<Button-1>", lambda event: execute_draw(update_display))
            else:
                gs.canvas.create_text(bet_x - 50, bet_y, text="trash", font=('Arial', 14, 'bold'), fill="red", tags="trash_icon")
                gs.canvas.tag_bind("trash_icon", "<Button-1>", lambda event: execute_draw(update_display))
            
            if gs.FLAG_photo_image:
                flag_x = p1_box_x + profile_box_width - 90
                flag_y = p1_box_y + profile_box_height - 30
                gs.canvas.create_image(flag_x, flag_y, image=gs.FLAG_photo_image, tags="flag_icon")
                gs.canvas.tag_bind("flag_icon", "<Button-1>", lambda event: handle_bet_call("FOLD"))
            else:
                gs.canvas.create_text(gs.WINDOW_WIDTH / 2 - 300, gs.WINDOW_HEIGHT - 200, text="FOLD", font=('Arial', 14, 'bold'), fill="red", tags="flag_icon")
                gs.canvas.tag_bind("flag_icon", "<Button-1>", lambda event: handle_bet_call("FOLD"))
         
        else: 
            if gs.trash_photo_image:
                trash_x = p2_box_x + 90
                trash_y = p2_box_y + 170
                gs.canvas.create_image(trash_x, trash_y, image=gs.trash_photo_image, tags="trash_icon")
                gs.canvas.tag_bind("trash_can_icon", "<Button-1>", lambda event: execute_draw(update_display))
            else:
                gs.canvas.create_text(trash_x, trash_y, text="trash", font=('Arial', 14, 'bold'), fill="red", tags="flag_icon")
                gs.canvas.tag_bind("trash_can_icon", "<Button-1>", lambda event: execute_draw(update_display))


    elif gs.game_state == "SHOWDOWN":
        gs.btn_action.place_forget()
        gs.status_bet.place_forget()
        
        if gs.btn_determine_winner: 
            gs.btn_determine_winner.config(state=tk.NORMAL)
            gs.btn_determine_winner.place(x=gs.WINDOW_WIDTH // 2, y=gs.WINDOW_HEIGHT // 2 + 200, anchor=tk.CENTER)

def deal_new_game():
    if gs.player_coins["P1"] < gs.ANTE_AMOUNT or gs.player_coins["P2"] < gs.ANTE_AMOUNT:
        messagebox.showerror("Koin Habis", "Salah satu pemain tidak memiliki cukup koin untuk Ante.")
        return

    gs.player_coins["P1"] -= gs.ANTE_AMOUNT
    gs.player_coins["P2"] -= gs.ANTE_AMOUNT
    gs.pot_coins = 2 * gs.ANTE_AMOUNT
    gs.current_bet = gs.ANTE_AMOUNT 
    
    gs.player_bet_in_round["P1"] = gs.ANTE_AMOUNT
    gs.player_bet_in_round["P2"] = gs.ANTE_AMOUNT
    
    create_deck()
    gs.player_hands["P1"] = [deal_card() for _ in range(5)]
    gs.player_hands["P2"] = [deal_card() for _ in range(5)]
    gs.player_scores["P1"] = "Siap Bertaruh"
    gs.player_scores["P2"] = "Siap Bertaruh"
    gs.selected_cards["P1"] = [False, False, False, False, False]
    gs.selected_cards["P2"] = [False, False, False, False, False]

    gs.game_state = "P1_BET"
    update_display()
    messagebox.showinfo("Mulai Ronde", f"Ronde dimulai! {gs.player_names['P1']} silakan bertaruh (BET) atau CALL taruhan minimum.")

def handle_bet_call(action):
    current_player = "P1" if gs.game_state == "P1_BET" else "P2"
    try:
        bet_amount_input = int(gs.bet_input_var.get())
        if bet_amount_input < 0: raise ValueError
    except ValueError:
        messagebox.showerror("Input Error", "Masukkan jumlah koin yang valid.")
        return
        
    target_bet_level = bet_amount_input if bet_amount_input > 0 else gs.current_bet
    already_paid = gs.player_bet_in_round[current_player]
    amount_to_pay = target_bet_level - already_paid 
    
    if target_bet_level < gs.current_bet:
        messagebox.showerror("Invalid Bet", f"Taruhan harus sama dengan atau lebih besar dari {gs.current_bet}.")
        return

    if gs.player_coins[current_player] < amount_to_pay:
        messagebox.showerror("Koin Tidak Cukup", f"Anda harus membayar {amount_to_pay} koin.")
        return
    
    gs.player_coins[current_player] -= amount_to_pay
    gs.pot_coins += amount_to_pay
    gs.player_bet_in_round[current_player] = target_bet_level 
   
    if target_bet_level > gs.current_bet:
        gs.current_bet = target_bet_level
    
    if action == "FOLD":
        winner = "P2" if current_player == "P1" else "P1"
        messagebox.showinfo("FOLD", f"{gs.player_names[current_player]} FOLD. {gs.player_names[winner]} memenangkan Pot ({gs.pot_coins})!")
        gs.player_coins[winner] += gs.pot_coins
        gs.pot_coins = 0
        gs.game_state = "ANTE"
        gs.player_turn = "P1"
        update_display()
        return

    try:
        bet_amount = int(gs.bet_input_var.get())
        if bet_amount < 0: raise ValueError
    except ValueError:
        messagebox.showerror("Input Error", "Masukkan jumlah koin yang valid.")
        return

    if bet_amount == 0 and gs.current_bet > 0:
        bet_amount = gs.current_bet
    
    bet_diff = bet_amount - gs.current_bet 
    
    if bet_amount < gs.current_bet and gs.current_bet > 0:
        messagebox.showerror("Invalid Bet", f"Taruhan harus sama dengan atau lebih besar dari {gs.current_bet}.")
        return
    
    if gs.player_coins[current_player] < bet_diff:
        messagebox.showerror("Koin Tidak Cukup", f"Anda hanya perlu membayar {bet_diff} (untuk mencapai {bet_amount}). Anda hanya memiliki {gs.player_coins[current_player]} koin.")
        return
    
    gs.player_coins[current_player] -= bet_diff
    gs.pot_coins += bet_diff
    
    next_state = ""
    
    if bet_amount > gs.current_bet:
        gs.current_bet = bet_amount
        next_state = "P2_BET" if current_player == "P1" else "P1_BET" 
        messagebox.showinfo("RAISE!", f"{gs.player_names[current_player]} menaikkan taruhan menjadi {gs.current_bet}. Giliran lawan.")
        
    elif bet_amount == gs.current_bet:
        if gs.game_state == "P1_BET":
            next_state = "P2_BET"
        elif gs.game_state == "P2_BET":
            next_state = "P1_DRAW"
            
        messagebox.showinfo("CALL!", f"{gs.player_names[current_player]} CALL. Taruhan berakhir.")

    gs.game_state = next_state
    
    if gs.game_state == "P1_DRAW":
        messagebox.showinfo("Fase Ganti Kartu", f"Taruhan pra-ganti kartu selesai. {gs.player_names['P1']} silakan ganti kartu (Klik kartu yang ingin diganti).")
    elif gs.game_state == "SHOWDOWN": 
        messagebox.showinfo("SHOWDOWN", "Semua taruhan selesai. Tekan 'Tentukan Pemenang'.")
        
    gs.bet_input_var.set("0")
    update_display()

def determine_round_winner():
    rank_p1 = get_hand_rank(gs.player_hands["P1"])
    rank_p2 = get_hand_rank(gs.player_hands["P2"])
    
    gs.player_scores["P1"] = get_hand_name(rank_p1)
    gs.player_scores["P2"] = get_hand_name(rank_p2)
    
    gs.game_state = "SHOWDOWN"
    update_display() 

    winner_msg = ""
    
    if rank_p1 > rank_p2:
        gs.player_coins["P1"] += gs.pot_coins
        winner_msg = f"{gs.player_names['P1']} MENANG dengan {get_hand_name(rank_p1)} dan mengambil {gs.pot_coins} koin!"
    elif rank_p2 > rank_p1:
        gs.player_coins["P2"] += gs.pot_coins
        winner_msg = f"{gs.player_names['P2']} MENANG dengan {get_hand_name(rank_p2)} dan mengambil {gs.pot_coins} koin!"
    else:
        split_amount = gs.pot_coins // 2
        gs.player_coins["P1"] += split_amount
        gs.player_coins["P2"] += split_amount
        winner_msg = f"Seri! Kedua pemain memiliki {get_hand_name(rank_p1)}. Pot ({gs.pot_coins}) dibagi rata."
    
    gs.pot_coins = 0
    gs.current_bet = 0
    messagebox.showinfo("Hasil Ronde", winner_msg)
    gs.game_state = "ANTE"
    update_display()

def reset_coins():
    gs.player_coins = {"P1": gs.INITIAL_COINS, "P2": gs.INITIAL_COINS}
    gs.pot_coins = 0
    gs.current_bet = 0
    gs.game_state = "ANTE"
    gs.player_hands["P1"] = []
    gs.player_hands["P2"] = []
    gs.player_scores["P1"] = ""
    gs.player_scores["P2"] = ""
    gs.selected_cards["P1"] = [False, False, False, False, False]
    gs.selected_cards["P2"] = [False, False, False, False, False]
    update_display()