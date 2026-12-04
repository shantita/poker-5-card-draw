import random
import game_state as gs
from tkinter import messagebox 
import csv

rank_map = {}
with open("rank_hand.csv", mode='r', newline='') as file:
    reader = csv.DictReader(file)
    for row in reader:
        rank_map[int(row['Rank'])] = row['Hand']

rank_map = dict(reversed(list(rank_map.items())))
summary_data = []
for rank, hand in rank_map.items():
    summary_data.append({
        'Rank': rank,
        'Hand': hand
    })
fieldnames = ['Rank', 'Hand']
with open('rank_hand_desc.csv', 'w', newline='') as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(summary_data)

def get_rank_value(card):
    rank = card[0]
    rank_map = {'2':2, '3':3, '4':4, '5':5, '6':6, '7':7, '8':8, '9':9, 'T':10, 'J':11, 'Q':12, 'K':13, 'A':14}
    return rank_map.get(rank, 0)

def get_hand_rank(hand):
    ranks = sorted([get_rank_value(card) for card in hand])
    suits = [card[-1] for card in hand]
    rank_counts = {}
    for r in ranks: rank_counts[r] = rank_counts.get(r, 0) + 1
    is_flush = max([suits.count(s) for s in set(suits)]) >= 5
    is_straight = False
    unique_ranks = sorted(list(set(ranks)))
    if len(unique_ranks) >= 5:
        for i in range(len(unique_ranks) - 4):
            if unique_ranks[i+4] - unique_ranks[i] == 4: is_straight = True; break
        if set([14, 2, 3, 4, 5]).issubset(set(unique_ranks)): is_straight = True
            
    if is_flush and is_straight: return (8, ranks[-1]) 
    if 4 in rank_counts.values(): return (7, [r for r,c in rank_counts.items() if c==4][0])
    if 3 in rank_counts.values() and 2 in rank_counts.values(): return (6, [r for r,c in rank_counts.items() if c==3][0])
    if is_flush: return (5, ranks[-1])
    if is_straight: return (4, ranks[-1])
    if 3 in rank_counts.values(): return (3, [r for r,c in rank_counts.items() if c==3][0])
    pairs = sorted([r for r, c in rank_counts.items() if c == 2], reverse=True)
    if len(pairs) == 2: return (2, pairs[0], pairs[1])
    if len(pairs) == 1: 
        kicker = sorted([r for r in ranks if r != pairs[0]], reverse=True)[0]
        return (1, pairs[0], kicker)
    return (0, ranks[-1])

def get_hand_name(hand_rank_tuple):
    return rank_map.get(hand_rank_tuple[0], "Unknown")

def create_deck():
    gs.deck.clear()
    suits = ['H', 'D', 'C', 'S']
    ranks_sorted = ['2', '3', '4', '5', '6', '7', '8', '9', 'T', 'J', 'Q', 'K', 'A'] 
    for suit in suits:
        for rank in ranks_sorted: gs.deck.append(rank + suit)
    random.shuffle(gs.deck)

def deal_card():
    if not gs.deck: create_deck()
    return gs.deck.pop()

def get_card_color(card):
    suit = card[-1]
    return "red" if suit in ['H', 'D'] else "black"

def toggle_card_selection(player_id, index, update_display_func):
    if gs.game_state not in ["P1_DRAW", "P2_DRAW"]:
        return

    current_player = "P1" if gs.game_state == "P1_DRAW" else "P2"
    if player_id != current_player:
        return

    gs.selected_cards[player_id][index] = not gs.selected_cards[player_id][index]
    update_display_func()

def execute_draw(update_display_func):
    
    current_player = "P1" if gs.game_state == "P1_DRAW" else "P2"
    
    cards_to_keep = []
    cards_to_replace_count = 0
    
    for i in range(5):
        if not gs.selected_cards[current_player][i]:
            cards_to_keep.append(gs.player_hands[current_player][i])
        else:
            cards_to_replace_count += 1
            
    new_cards = [deal_card() for _ in range(cards_to_replace_count)]
    gs.player_hands[current_player] = cards_to_keep + new_cards
    
    gs.selected_cards[current_player] = [False, False, False, False, False]
    
    if gs.game_state == "P1_DRAW":
        gs.game_state = "P2_DRAW"
        messagebox.showinfo("Giliran Ganti Kartu", f"{gs.player_names['P2']}, silakan pilih kartu yang akan diganti (maks. 5).")
    elif gs.game_state == "P2_DRAW":
        gs.game_state = "SHOWDOWN"
        messagebox.showinfo("Ganti Kartu Selesai", "Semua ganti kartu selesai. Tekan 'Tentukan Pemenang'.")
        
    update_display_func()