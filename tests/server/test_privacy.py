import copy
import json

import pytest

from server_helpers import collect_card_ids, of_type, run_match, sorted_hand_json, until_snapshot


def check_snapshot(view, recipient, match, tokens):
    text = json.dumps(view)
    for token in tokens:
        assert token not in text
    if match is None or view["match"] is None:
        return
    pause = view["match"]["pause"]
    if pause is not None:
        if pause["review_cards"] is not None:
            assert pause["kind"] == "review"
            assert pause["reviewer"] == recipient
        view = copy.deepcopy(view)
        view["match"]["pause"]["reveal"] = None
    own = {card.id for card in match.hands.get(recipient, [])}
    foreign = {card.id for player, hand in match.hands.items() if player != recipient for card in hand}
    seen = collect_card_ids(view)
    assert not (seen & foreign), f"snapshot for {recipient} leaks {sorted(seen & foreign)}"
    assert seen <= own
    assert view["match"]["hand"] == sorted_hand_json(match.hands.get(recipient, []))
    for seat in view["match"]["seats"]:
        assert seat["card_count"] == len(match.hands[seat["player_id"]])


@pytest.mark.parametrize("count,seed,chaos", [(3, 1, 300), (4, 2, 400), (5, 3, 300)])
def test_snapshots_never_leak_cards_or_tokens(harness, count, seed, chaos):
    players = harness.lobby(count)
    tokens = [p.token for p in players]
    match, result = harness.start(players)
    for player in players:
        check_snapshot(result[player.player_id][1], player.player_id, match, tokens)
    stats = {"snapshots": 0, "reveals": 0, "reviews": 0, "taker": None}

    def observe(payload, actor, result, m):
        for player in players:
            events, view = result[player.player_id]
            assert view["you"] == player.player_id
            check_snapshot(view, player.player_id, m, tokens)
            stats["snapshots"] += 1
            for event in events:
                text = json.dumps(event)
                for token in tokens:
                    assert token not in text
            reveals = of_type(events, "reveal")
            stats["reveals"] += len(reveals)
            if reveals:
                assert payload == {"type": "challenge"}
                stats["taker"] = reveals[-1]["pile_taker"]
                reveal = {key: value for key, value in reveals[-1].items() if key != "type"}
                assert view["match"]["pause"]["reveal"] == reveal
            reviews = of_type(events, "pile_review")
            stats["reviews"] += len(reviews)
            if reviews:
                assert payload is None
                assert stats["taker"] == player.player_id
                assert view["match"]["pause"]["review_cards"] == reviews[-1]["cards"]

    run_match(harness, players, seed=seed, chaos_steps=chaos, observe=observe)
    assert match.is_over
    assert harness.room(players[0]).phase == "results"
    assert stats["reveals"] > 0
    assert stats["reviews"] > 0
    for player in players:
        harness.connect(player)
        view = None
        for other in players:
            _, other_view = until_snapshot(other.ws)
            if other is player:
                view = other_view
        check_snapshot(view, player.player_id, match, tokens)


def test_lobby_snapshots_contain_no_tokens(harness):
    players = harness.lobby(5, connect=False)
    tokens = [p.token for p in players]
    connected = []
    for player in players:
        harness.connect(player)
        connected.append(player)
        for other in connected:
            _, view = until_snapshot(other.ws)
            text = json.dumps(view)
            for token in tokens:
                assert token not in text
