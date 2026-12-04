import unittest
import game_logic as gl

class MockMessagebox:
    @staticmethod
    def showinfo(title, message):
        pass
gl.messagebox = MockMessagebox 

class MockGameState:
    def __init__(self):
        self.deck = []
        self.game_state = "SETUP"
        self.selected_cards = {"P1": [False]*5, "P2": [False]*5}
        self.player_hands = {"P1": [], "P2": []}
        self.player_names = {"P1": "Player 1", "P2": "Player 2"}

gs_mock = MockGameState()
gl.gs = gs_mock 

class TestPokerGame(unittest.TestCase):

    def setUp(self):
        self.gs = MockGameState()
        gl.gs = self.gs 
        gl.create_deck() 

    def test_get_rank_value(self):
        self.assertEqual(gl.get_rank_value('2S'), 2)
        self.assertEqual(gl.get_rank_value('TH'), 10)
        self.assertEqual(gl.get_rank_value('AD'), 14)
        self.assertEqual(gl.get_rank_value('ZZ'), 0) 

    def test_create_deck_and_deal(self):
        self.assertEqual(len(self.gs.deck), 52)
        card = gl.deal_card()
        self.assertIsInstance(card, str)
        self.assertEqual(len(self.gs.deck), 51)
        
    def test_get_hand_name(self):
        self.assertEqual(gl.get_hand_name((8, 14)), "Straight Flush") 
        self.assertEqual(gl.get_hand_name((0, 14)), "High Card")
        self.assertEqual(gl.get_hand_name((99,)), "Unknown")

    def test_high_card(self):
        hand = ['2S', '4C', '6H', '8D', 'JH'] 
        self.assertEqual(gl.get_hand_rank(hand), (0, 11))

    def test_one_pair(self):
        hand = ['AS', 'AD', 'KH', '4C', '3D'] 
        self.assertEqual(gl.get_hand_rank(hand), (1, 14, 13))

    def test_two_pair(self):
        hand = ['KS', 'KD', '3H', '3C', 'QD'] 
        self.assertEqual(gl.get_hand_rank(hand), (2, 13, 3)) 

    def test_three_of_a_kind(self):
        hand = ['7S', '7D', '7H', 'KC', 'QD']
        self.assertEqual(gl.get_hand_rank(hand), (3, 7))

    def test_straight(self):
        hand = ['6S', '5D', '4H', '3C', '2S'] 
        self.assertEqual(gl.get_hand_rank(hand), (4, 6)) 
        hand2 = ['TD', '9D', '8H', '7S', '6C'] 
        self.assertEqual(gl.get_hand_rank(hand2), (4, 10))

    def test_flush(self):
        hand = ['AS', 'KS', 'JS', '4S', '2S']
        self.assertEqual(gl.get_hand_rank(hand), (5, 14))

    def test_full_house(self):
        hand = ['AS', 'AD', 'AH', 'KD', 'KC'] 
        self.assertEqual(gl.get_hand_rank(hand), (6, 14)) 

    def test_four_of_a_kind(self):
        hand = ['TS', 'TD', 'TH', 'TC', 'AC'] 
        self.assertEqual(gl.get_hand_rank(hand), (7, 10))

    def test_straight_flush(self):
        hand = ['KS', 'QS', 'JS', 'TS', '9S'] 
        self.assertEqual(gl.get_hand_rank(hand), (8, 13))
        hand_royal = ['AS', 'KS', 'QS', 'JS', 'TS']
        self.assertEqual(gl.get_hand_rank(hand_royal), (8, 14))

    def test_toggle_card_selection_success(self):
        self.gs.game_state = "P1_DRAW"
        gl.toggle_card_selection("P1", 2, lambda: None) 
        self.assertTrue(self.gs.selected_cards['P1'][2])
        self.assertFalse(self.gs.selected_cards['P1'][1])

    def test_toggle_card_selection_fail_wrong_player(self):
        self.gs.game_state = "P1_DRAW"
        gl.toggle_card_selection("P2", 0, lambda: None)
        self.assertFalse(self.gs.selected_cards['P2'][0])

    def test_toggle_card_selection_fail_wrong_state(self):
        self.gs.game_state = "SHOWDOWN"
        gl.toggle_card_selection("P1", 0, lambda: None)
        self.assertFalse(self.gs.selected_cards['P1'][0])

    def test_execute_draw_player1(self):
        self.gs.game_state = "P1_DRAW"
        self.gs.player_hands["P1"] = ['AH', 'KH', 'QH', 'JH', 'TH'] 
        deck_size_before = len(self.gs.deck)
        
        self.gs.selected_cards["P1"][0] = True
        self.gs.selected_cards["P1"][4] = True
        
        gl.execute_draw(lambda: None)
        
        self.assertEqual(len(self.gs.player_hands["P1"]), 5)
        self.assertIn('KH', self.gs.player_hands["P1"])
        self.assertIn('QH', self.gs.player_hands["P1"])
        self.assertIn('JH', self.gs.player_hands["P1"])
        self.assertEqual(len(self.gs.deck), deck_size_before - 2)
        self.assertEqual(self.gs.game_state, "P2_DRAW")
        self.assertListEqual(self.gs.selected_cards["P1"], [False] * 5)
        
    def test_execute_draw_player2_and_showdown(self):
        self.gs.game_state = "P2_DRAW"
        self.gs.player_hands["P2"] = ['AH', 'KH', 'QH', 'JH', 'TH']
        deck_size_before = len(self.gs.deck)

        self.gs.selected_cards["P2"] = [True] * 5
        
        gl.execute_draw(lambda: None)
        
        self.assertEqual(len(self.gs.player_hands["P2"]), 5)
        self.assertEqual(len(self.gs.deck), deck_size_before - 5) 
        self.assertEqual(self.gs.game_state, "SHOWDOWN")
        self.assertListEqual(self.gs.selected_cards["P2"], [False] * 5)


if __name__ == '__main__':
    unittest.main()