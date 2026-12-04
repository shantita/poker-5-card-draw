from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "image"

WINDOW_WIDTH = 950
WINDOW_HEIGHT = 800 
CARD_WIDTH = 80
CARD_HEIGHT = 120
CARD_SPACING = 15
PLAYER_HAND_Y = [100, 450]
PLAYER_LABEL_Y = [50, 400]

INITIAL_COINS = 1000
ANTE_AMOUNT = 100

deck = []
player_hands = {"P1": [], "P2": []}
player_scores = {"P1": "", "P2": ""}
player_coins = {"P1": INITIAL_COINS, "P2": INITIAL_COINS}
player_bet_in_round = {"P1": 0, "P2": 0}
pot_coins = 0
current_bet = 0 
player_turn = "P1"
game_state = "ANTE"
selected_cards = {"P1": [False, False, False, False, False], "P2": [False, False, False, False, False]} 
current_page = "MENU"

player_names = {"P1": "Player 1", "P2": "Player 2"}
player_profile_images = {"P1": None, "P2": None}
DEFAULT_P1_IMAGE_PATH = str(IMAGE_DIR / "sukuna.jpg")
DEFAULT_P2_IMAGE_PATH = str(IMAGE_DIR / "gojo.jpg")
player_profile_image_paths = {"P1": DEFAULT_P1_IMAGE_PATH, "P2": DEFAULT_P2_IMAGE_PATH}
background_image_path = str(IMAGE_DIR / "background.jpg")
background_photo_image = None
FLAG_IMAGE_PATH = str(IMAGE_DIR / "flag.png")
FLAG_photo_image = None 
trash_image_path = str(IMAGE_DIR / "trash.png")
trash_photo_image = None
bg_customize_image_path = str(IMAGE_DIR / "bgcostumize.jpg")
bg_cutomize_photo_image = None

bet_input_var = None 
root = None
menu_frame = None
game_frame = None
customize_frame = None
canvas = None 
status_bet = None
entry_bet = None
btn_action = None
btn_determine_winner = None

p1_name_entry = None
p2_name_entry = None
p1_image_label = None
p2_image_label = None