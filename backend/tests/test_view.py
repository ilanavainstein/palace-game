from view import make_view
from helpers import make_state

def test_make_state():
    state = make_state(hands=[[2,3,4]],face_ups=[[],[3,6]],face_downs=[[2,10,8]],draw_pile=[4])
    assert len(state.players[0].hand)==3
    assert len(state.players[1].hand)==3
    assert len(state.players[0].face_up)==0
    assert len(state.players[1].face_up)==2
    assert state.draw_pile.cards[-1].number==4

def test_player_cards():
    state = make_state(hands=[[2,3,4]],face_ups=[[],[3,6]],face_downs=[[2,10,8]],draw_pile=[4])
    view = make_view(state)
    assert view["you"]["hand"][0]["number"]==2
    assert len(view["you"]["face_up"])==0
    assert view["you"]["face_down_count"]==3

def test_opponent_cards():
    state = make_state(num_players=3, hands=[[2,3,4]],face_ups=[[],[3,6]],face_downs=[[2,10,8]],draw_pile=[4])
    view = make_view(state)
    assert isinstance(view["opponents"], list)
    assert len(view["opponents"])==2
    assert view["opponents"][0]["face_up"][0]["number"]==3
    assert view["opponents"][0]["hand_count"]==3
    assert view["opponents"][0]["face_down_count"]==3

def test_piles():
    state = make_state(num_players=2, hands=[[2,3,4]],face_ups=[[],[3,6]],face_downs=[[2,10,8]],draw_pile=[3,5],discard_pile=[4,9],bomb_pile=[6,11])
    view = make_view(state)
    assert view["draw_count"]==34
    assert view["discard"]["count"]==2
    assert view["discard"]["top"]["number"]==9
    assert view["discard"]["effective"]["number"]==4
    assert view["bomb"]["count"]==2
    assert view["bomb"]["top"]["number"]==11

def test_moves():
    state = make_state(num_players=2, hands=[[2,3,11]],face_ups=[[],[3,6]],face_downs=[[2,10,8]],draw_pile=[3,5],discard_pile=[8,9],bomb_pile=[6,11])
    view = make_view(state)
    legal = view["legal_moves"]
    assert len(legal)==2
    assert isinstance(legal[0],list)
    assert any(card[0]["number"]==2 for card in legal)
    assert any(card[0]["number"]==11 for card in legal)
    assert view["actions"]==["play"]
    assert view["playing_deck"]=="hand"

def test_no_legal_moves():
    state = make_state(num_players=2, hands=[[3,3,4]],face_ups=[[],[3,6]],face_downs=[[2,10,8]],draw_pile=[3,5],discard_pile=[8,9],bomb_pile=[6,11])
    view = make_view(state)
    assert view["legal_moves"]==[]
    assert view["actions"]==["pick up", "risk"]
    assert view["playing_deck"]=="hand"

def test_must_pick_up():
    state = make_state(num_players=2, hands=[[3,3,4]],face_ups=[[],[3,6]],face_downs=[[2,10,8]],draw_pile=[],discard_pile=[8,9],bomb_pile=[6,11])
    view = make_view(state)
    assert view["legal_moves"]==[]
    assert view["actions"]==["pick up"]

def test_moves_other_turn():
    state = make_state(num_players=2, hands=[[2,3,4]],face_ups=[[],[3,6]],face_downs=[[2,10,8]],draw_pile=[],discard_pile=[8,9],bomb_pile=[6,11],turn=1)
    view = make_view(state)
    assert view["legal_moves"]==[]
    assert view["actions"]==[]
    assert view["playing_deck"] is None

def test_playing_hand():
    state = make_state(num_players=2, hands=[[]],face_ups=[[],[3,6]],face_downs=[[2,10,8]],draw_pile=[],discard_pile=[8,9],bomb_pile=[6,11])
    view = make_view(state)
    assert view["playing_deck"]=="face_down"