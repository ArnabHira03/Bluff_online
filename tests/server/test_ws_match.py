import pytest

from bluff.engine import Rank

from server_helpers import (
    assert_silent,
    bluff_call,
    card_json,
    engine_error,
    expect_close,
    expect_error,
    match_state,
    of_type,
    recv,
    run_match,
    sorted_hand_json,
    true_call,
    until_snapshot,
)


def seat_of(view, player_id):
    return next(seat for seat in view["match"]["seats"] if seat["player_id"] == player_id)


def member_ids(view):
    return [member["player_id"] for member in view["members"]]


def roles(harness, players, match):
    lead = harness.by_id(players, match.turn)
    others = [p for p in players if p is not lead]
    return lead, others


def assert_rejected(harness, players, sender, payload, message):
    match = harness.room(players[0]).match
    room = harness.room(players[0])
    before = match_state(match)
    phase, host = room.phase, room.host
    seq = sender.send(payload)
    expect_error(sender.ws, seq, message)
    for player in players:
        if player.ws is not None:
            assert_silent(player.ws, 0.1)
    assert match_state(match) == before
    assert (room.phase, room.host) == (phase, host)
    assert room.match is match


def test_call_play_broadcasts_and_toasts_next_player(harness):
    players, match, _ = harness.started(3)
    lead, _ = roles(harness, players, match)
    card_ids, rank = true_call(match, lead.player_id)
    lead.send({"type": "call_play", "card_ids": card_ids, "rank": rank})
    result = harness.collect(players)
    nxt = match.turn
    assert nxt != lead.player_id
    for player in players:
        events, view = result[player.player_id]
        toasts = of_type(events, "turn_toast")
        assert toasts == ([{"type": "turn_toast"}] if player.player_id == nxt else [])
        assert of_type(events, "reveal") == []
        snap = view["match"]
        assert snap["turn"] == nxt
        assert snap["challenge_right"] == nxt
        assert snap["last_placer"] == lead.player_id
        assert snap["round_rank"] == rank
        assert snap["pile_count"] == 1
        assert snap["claim_log"] == [
            {"player": lead.player_id, "kind": "play", "count": 1, "call": True, "timed_out": False}
        ]
        assert seat_of(view, lead.player_id)["card_count"] == len(match.hands[lead.player_id])
        assert snap["hand"] == sorted_hand_json(match.hands[player.player_id])


def test_claim_log_builds_and_clears_on_new_round(harness):
    players, match, _ = harness.started(3)
    lead, _ = roles(harness, players, match)
    card_ids, rank = true_call(match, lead.player_id)
    extra = next(c.id for c in match.hands[lead.player_id] if c.id not in card_ids)
    lead.send({"type": "call_play", "card_ids": card_ids + [extra], "rank": rank})
    harness.collect(players)
    second = harness.by_id(players, match.turn)
    second.send({"type": "pass"})
    harness.collect(players)
    third = harness.by_id(players, match.turn)
    played = next(c.id for c in match.hands[third.player_id])
    third.send({"type": "play", "card_ids": [played]})
    result = harness.collect(players)
    expected = [
        {"player": lead.player_id, "kind": "play", "count": 2, "call": True, "timed_out": False},
        {"player": second.player_id, "kind": "pass", "count": None, "call": False, "timed_out": False},
        {"player": third.player_id, "kind": "play", "count": 1, "call": False, "timed_out": False},
    ]
    for player in players:
        assert result[player.player_id][1]["match"]["claim_log"] == expected
        assert result[player.player_id][1]["match"]["pile_count"] == 3
    assert match.turn == lead.player_id
    lead.send({"type": "pass"})
    result = harness.collect(players)
    assert match.turn == second.player_id
    harness.by_id(players, match.turn).send({"type": "pass"})
    result = harness.collect(players)
    assert match.turn == third.player_id
    third.send({"type": "pass"})
    result = harness.collect(players)
    assert match.pile == []
    for player in players:
        snap = result[player.player_id][1]["match"]
        assert snap["claim_log"] == []
        assert snap["pile_count"] == 0
        assert snap["round_rank"] is None
        assert snap["lead"] == match.lead
    new_lead = match.lead
    for player in players:
        toasts = of_type(result[player.player_id][0], "turn_toast")
        assert len(toasts) == (1 if player.player_id == new_lead else 0)


def test_failed_challenge_reveal_and_pile_review(harness):
    players, match, _ = harness.started(3)
    lead, _ = roles(harness, players, match)
    card_ids, rank = true_call(match, lead.player_id)
    played = [match.cards[i] for i in card_ids]
    lead.send({"type": "call_play", "card_ids": card_ids, "rank": rank})
    harness.collect(players)
    challenger = harness.by_id(players, match.turn)
    challenger.send({"type": "challenge"})
    result = harness.collect(players)
    expected_reveal = {
        "type": "reveal",
        "challenger": challenger.player_id,
        "placer": lead.player_id,
        "cards": [card_json(c) for c in played],
        "success": False,
        "pile_taker": challenger.player_id,
    }
    for player in players:
        events, view = result[player.player_id]
        assert events == [expected_reveal]
        assert view["match"]["claim_log"] == [
            {"player": lead.player_id, "kind": "play", "count": 1, "call": True, "timed_out": False}
        ]
        assert view["match"]["pile_count"] == 0
        assert view["match"]["pause"]["kind"] == "reveal"
    challenger_view = result[challenger.player_id][1]
    hand_ids = {c["id"] for c in challenger_view["match"]["hand"]}
    assert set(card_ids) <= hand_ids
    harness.advance(harness.reveal_seconds)
    result = harness.collect(players)
    for player in players:
        events, view = result[player.player_id]
        if player is challenger:
            assert events == [{"type": "pile_review", "cards": [card_json(c) for c in played]}]
        else:
            assert events == []
        assert view["match"]["pause"]["kind"] == "review"
    challenger.send({"type": "skip_review"})
    result = harness.collect(players)
    new_lead = match.turn
    for player in players:
        events, view = result[player.player_id]
        assert events == ([{"type": "turn_toast"}] if player.player_id == new_lead else [])
        assert view["match"]["claim_log"] == []
        assert view["match"]["pause"] is None


def test_successful_challenge_pile_goes_to_placer(harness):
    players, match, _ = harness.started(3)
    lead, _ = roles(harness, players, match)
    first_ids, rank = bluff_call(match, lead.player_id)
    lead.send({"type": "call_play", "card_ids": first_ids, "rank": rank})
    harness.collect(players)
    second = harness.by_id(players, match.turn)
    second_card = next(c for c in match.hands[second.player_id] if c.rank is not None and c.rank.value != rank)
    second.send({"type": "play", "card_ids": [second_card.id]})
    harness.collect(players)
    third = harness.by_id(players, match.turn)
    assert third is not second and third is not lead
    third.send({"type": "challenge"})
    result = harness.collect(players)
    pile = [card_json(match.cards[first_ids[0]]), card_json(second_card)]
    for player in players:
        events, view = result[player.player_id]
        reveals = of_type(events, "reveal")
        assert reveals == [
            {
                "type": "reveal",
                "challenger": third.player_id,
                "placer": second.player_id,
                "cards": [card_json(second_card)],
                "success": True,
                "pile_taker": second.player_id,
            }
        ]
        assert of_type(events, "pile_review") == []
        assert seat_of(view, second.player_id)["card_count"] == len(match.hands[second.player_id])
    assert match.cards[first_ids[0]] in match.hands[second.player_id]
    harness.advance(harness.reveal_seconds)
    result = harness.collect(players)
    for player in players:
        events, view = result[player.player_id]
        if player is second:
            assert of_type(events, "pile_review") == [{"type": "pile_review", "cards": pile}]
            assert view["match"]["pause"]["review_cards"] == pile
        else:
            assert of_type(events, "pile_review") == []
            assert view["match"]["pause"]["review_cards"] is None


def test_challenge_against_leaver_sets_pile_aside(harness):
    players, match, _ = harness.started(4)
    lead, _ = roles(harness, players, match)
    card_ids, rank = bluff_call(match, lead.player_id)
    lead.send({"type": "call_play", "card_ids": card_ids, "rank": rank})
    harness.collect(players)
    challenger = harness.by_id(players, match.turn)
    lead.send({"type": "leave"})
    expect_close(lead.ws, 1000)
    lead.ws = None
    remaining = [p for p in players if p is not lead]
    harness.collect(remaining)
    assert match.challenge_right == challenger.player_id
    challenger.send({"type": "challenge"})
    result = harness.collect(remaining)
    for player in remaining:
        events, _ = result[player.player_id]
        reveals = of_type(events, "reveal")
        assert len(reveals) == 1
        assert reveals[0]["success"] is True
        assert reveals[0]["placer"] == lead.player_id
        assert reveals[0]["pile_taker"] is None
        assert of_type(events, "pile_review") == []


def test_reconnect_during_match_gets_latest_snapshot(harness):
    players, match, _ = harness.started(3)
    lead, others = roles(harness, players, match)
    away = others[0]
    harness.disconnect(away)
    rest = [p for p in players if p is not away]
    result = harness.collect(rest)
    for player in rest:
        seat = seat_of(result[player.player_id][1], away.player_id)
        assert seat["connected"] is False
        assert seat["status"] == "active"
    card_ids, rank = true_call(match, lead.player_id)
    lead.send({"type": "call_play", "card_ids": card_ids, "rank": rank})
    harness.collect(rest)
    harness.connect(away)
    result = harness.collect(players)
    view = result[away.player_id][1]
    assert view["phase"] == "playing"
    assert view["match"]["pile_count"] == 1
    assert view["match"]["round_rank"] == rank
    assert view["match"]["turn"] == match.turn
    assert view["match"]["hand"] == sorted_hand_json(match.hands[away.player_id])
    assert seat_of(view, away.player_id)["connected"] is True


def test_out_of_turn_play_rejected(harness):
    players, match, _ = harness.started(3)
    lead, others = roles(harness, players, match)
    sender = others[0]
    card = match.hands[sender.player_id][0]
    message = engine_error(match, "call_play", sender.player_id, [card.id], Rank.TWO)
    assert_rejected(harness, players, sender, {"type": "call_play", "card_ids": [card.id], "rank": "2"}, message)
    assert_rejected(harness, players, sender, {"type": "pass"}, engine_error(match, "pass_", sender.player_id))


def test_lead_cannot_pass(harness):
    players, match, _ = harness.started(3)
    lead, _ = roles(harness, players, match)
    assert_rejected(harness, players, lead, {"type": "pass"}, engine_error(match, "pass_", lead.player_id))


def test_lead_cannot_play_without_call(harness):
    players, match, _ = harness.started(3)
    lead, _ = roles(harness, players, match)
    card = match.hands[lead.player_id][0]
    message = engine_error(match, "play", lead.player_id, [card.id])
    assert_rejected(harness, players, lead, {"type": "play", "card_ids": [card.id]}, message)


def test_challenge_without_right(harness):
    players, match, _ = harness.started(3)
    lead, _ = roles(harness, players, match)
    message = engine_error(match, "challenge", lead.player_id)
    assert_rejected(harness, players, lead, {"type": "challenge"}, message)


def test_card_not_in_hand(harness):
    players, match, _ = harness.started(3)
    lead, others = roles(harness, players, match)
    foreign = match.hands[others[0].player_id][0].id
    message = engine_error(match, "call_play", lead.player_id, [foreign], Rank.TWO)
    assert_rejected(harness, players, lead, {"type": "call_play", "card_ids": [foreign], "rank": "2"}, message)


def test_empty_and_duplicate_cards(harness):
    players, match, _ = harness.started(3)
    lead, _ = roles(harness, players, match)
    own = match.hands[lead.player_id][0].id
    message = engine_error(match, "call_play", lead.player_id, [], Rank.TWO)
    assert_rejected(harness, players, lead, {"type": "call_play", "card_ids": [], "rank": "2"}, message)
    message = engine_error(match, "call_play", lead.player_id, [own, own], Rank.TWO)
    assert_rejected(harness, players, lead, {"type": "call_play", "card_ids": [own, own], "rank": "2"}, message)


@pytest.mark.parametrize("rank", ["1", "11", "Joker", "", "joker", "B"])
def test_invalid_rank(harness, rank):
    players, match, _ = harness.started(3)
    lead, _ = roles(harness, players, match)
    own = match.hands[lead.player_id][0].id
    assert_rejected(harness, players, lead, {"type": "call_play", "card_ids": [own], "rank": rank}, "invalid rank")


@pytest.mark.parametrize(
    "payload",
    [
        {"type": "call_play", "card_ids": [0]},
        {"type": "call_play", "rank": "2"},
        {"type": "call_play", "card_ids": "0", "rank": "2"},
        {"type": "call_play", "card_ids": [0, "a"], "rank": "2"},
        {"type": "call_play", "card_ids": None, "rank": "2"},
        {"type": "call_play", "card_ids": [0], "rank": 5},
        {"type": "play"},
        {"type": "play", "card_ids": 3},
        {"type": "play", "card_ids": ["x"]},
    ],
)
def test_invalid_message_fields_in_match(harness, payload):
    players, match, _ = harness.started(3)
    lead, _ = roles(harness, players, match)
    assert_rejected(harness, players, lead, payload, "invalid message")


def test_kick_connected_player_during_match(harness):
    players, match, _ = harness.started(3)
    assert_rejected(harness, players, players[0], {"type": "kick", "player_id": players[1].player_id}, "player is connected")


def test_kick_no_such_player_during_match(harness):
    players, match, _ = harness.started(3)
    assert_rejected(harness, players, players[0], {"type": "kick", "player_id": "00000000"}, "no such player")


def test_kick_not_host_during_match(harness):
    players, match, _ = harness.started(3)
    harness.disconnect(players[2])
    harness.collect(players[:2])
    assert_rejected(harness, players, players[1], {"type": "kick", "player_id": players[2].player_id}, "not host")


def test_kick_disconnected_player_during_match_becomes_leaver(harness):
    players, match, _ = harness.started(4)
    host = players[0]
    turn_holder = harness.by_id(players, match.turn)
    target = turn_holder if turn_holder is not host else players[1]
    harness.disconnect(target)
    rest = [p for p in players if p is not target]
    harness.collect(rest)
    host.send({"type": "kick", "player_id": target.player_id})
    result = harness.collect(rest)
    assert target.player_id in match.leavers
    for player in rest:
        events, view = result[player.player_id]
        assert target.player_id not in member_ids(view)
        seat = seat_of(view, target.player_id)
        assert seat["status"] == "leaver"
        assert seat["nickname"] == target.nickname
        assert seat["connected"] is False
        assert seat["card_count"] == 0
        assert view["match"]["turn"] == match.turn
        assert view["match"]["turn"] != target.player_id
    ws = harness.open_socket(target.code, target.token)
    assert recv(ws)["message"] == "invalid room or token"
    expect_close(ws, 4001)


def test_leave_during_match(harness):
    players, match, _ = harness.started(4)
    leaver = players[2]
    leaver.send({"type": "leave"})
    seen = expect_close(leaver.ws, 1000)
    assert of_type(seen, "error") == []
    leaver.ws = None
    rest = [p for p in players if p is not leaver]
    result = harness.collect(rest)
    assert match.leavers == [leaver.player_id]
    assert harness.room(players[0]).phase == "playing"
    for player in rest:
        view = result[player.player_id][1]
        assert member_ids(view) == [p.player_id for p in rest]
        seat = seat_of(view, leaver.player_id)
        assert seat["status"] == "leaver"
        assert seat["nickname"] == leaver.nickname
        assert seat["connected"] is False
        assert seat["place"] is None
        assert [s["player_id"] for s in view["match"]["seats"]] == [p.player_id for p in players]


def test_host_leave_during_match_passes_host(harness):
    players, match, _ = harness.started(3)
    host = players[0]
    host.send({"type": "leave"})
    expect_close(host.ws, 1000)
    host.ws = None
    rest = players[1:]
    result = harness.collect(rest)
    assert harness.room(rest[0]).host == rest[0].player_id
    for player in rest:
        assert result[player.player_id][1]["host"] == rest[0].player_id


def test_leaves_ending_match_move_to_results(harness):
    players, match, _ = harness.started(3)
    first, second, last = players[1], players[2], players[0]
    first.send({"type": "leave"})
    expect_close(first.ws, 1000)
    first.ws = None
    harness.collect([last, second])
    second.send({"type": "leave"})
    expect_close(second.ws, 1000)
    second.ws = None
    result = harness.collect([last])
    assert match.is_over
    room = harness.room(last)
    assert room.phase == "results"
    view = result[last.player_id][1]
    assert view["phase"] == "results"
    assert view["match"]["is_over"] is True
    assert view["match"]["turn"] is None
    assert view["match"]["ranking"] == [
        {"player_id": last.player_id, "nickname": last.nickname, "result": "unplaced", "place": None},
        {"player_id": second.player_id, "nickname": second.nickname, "result": "leaver", "place": None},
        {"player_id": first.player_id, "nickname": first.nickname, "result": "leaver", "place": None},
    ]


def test_finished_player_leave_removes_only_from_room(harness):
    players, match, _ = harness.started(4)
    run_match(harness, players, stop=lambda m: len(m.finished) >= 1)
    assert not match.is_over
    finisher = harness.by_id(players, match.finished[0])
    before = match_state(match)
    finisher.send({"type": "leave"})
    expect_close(finisher.ws, 1000)
    finisher.ws = None
    rest = [p for p in players if p is not finisher]
    result = harness.collect(rest)
    assert match_state(match) == before
    for player in rest:
        view = result[player.player_id][1]
        assert finisher.player_id not in member_ids(view)
        seat = seat_of(view, finisher.player_id)
        assert seat["status"] == "finished"
        assert seat["place"] == 1
        assert seat["connected"] is False


def play_to_results(harness, count=3, seed=11):
    players, match, _ = harness.started(count)
    run_match(harness, players, seed=seed)
    return players, match


def test_match_end_moves_to_results_with_ranking(harness):
    players, match, _ = harness.started(4)
    final = {}

    def observe(payload, actor, result, m):
        final.update(result)

    run_match(harness, players, observe=observe)
    room = harness.room(players[0])
    assert room.phase == "results"
    nick = {p.player_id: p.nickname for p in players}
    expected = [
        {"player_id": s.player, "nickname": nick[s.player], "result": s.result, "place": s.place}
        for s in match.ranking()
    ]
    for player in players:
        view = final[player.player_id][1]
        assert view["phase"] == "results"
        assert view["match"]["is_over"] is True
        assert view["match"]["ranking"] == expected
        assert view["match"]["turn"] is None
        assert view["match"]["challenge_right"] is None
        for seat in view["match"]["seats"]:
            if seat["player_id"] in match.finished:
                assert seat["status"] == "finished"
                assert seat["place"] == match.finished.index(seat["player_id"]) + 1


def test_ranking_is_null_while_playing(harness):
    players, match, result = harness.started(3)
    for player in players:
        assert result[player.player_id][1]["match"]["ranking"] is None


def test_results_phase_rules(harness):
    players, match = play_to_results(harness)
    host = players[0]
    response = harness.client.post(f"/api/rooms/{host.code}/join", json={"nickname": "Late"})
    assert response.status_code == 409
    assert response.json() == {"detail": "match started"}
    info = harness.client.get(f"/api/rooms/{host.code}").json()
    assert info["joinable"] is False
    assert_rejected(harness, players, host, {"type": "start"}, "not in lobby")
    assert_rejected(harness, players, host, {"type": "settings", "turn_timer": 15}, "not in lobby")
    assert_rejected(harness, players, players[1], {"type": "rematch"}, "not host")


@pytest.mark.parametrize("payload", [{"type": "pass"}, {"type": "challenge"}, {"type": "play", "card_ids": [0]}])
def test_turn_actions_in_results(harness, payload):
    players, match = play_to_results(harness)
    host = players[0]
    room = harness.room(host)
    before = match_state(match)
    seq = host.send(payload)
    message = recv(host.ws)
    assert message["type"] == "error"
    assert message["seq"] == seq
    assert message["message"] in ("not playing", "match is over")
    assert match_state(match) == before
    assert room.phase == "results"
    for player in players[1:]:
        assert_silent(player.ws, 0.1)


def test_kick_in_results_is_rejected(harness):
    players, match = play_to_results(harness)
    host = players[0]
    harness.disconnect(players[1])
    harness.collect([players[0], players[2]])
    seq = host.send({"type": "kick", "player_id": players[1].player_id})
    message = recv(host.ws)
    assert message["type"] == "error"
    assert message["seq"] == seq
    assert_silent(players[2].ws, 0.1)
    assert harness.room(host).phase == "results"


def test_leave_in_results(harness):
    players, match = play_to_results(harness)
    leaver = players[1]
    before = match_state(match)
    leaver.send({"type": "leave"})
    expect_close(leaver.ws, 1000)
    leaver.ws = None
    rest = [p for p in players if p is not leaver]
    result = harness.collect(rest)
    assert match_state(match) == before
    for player in rest:
        view = result[player.player_id][1]
        assert view["phase"] == "results"
        assert leaver.player_id not in member_ids(view)
        assert seat_of(view, leaver.player_id)["connected"] is False


def test_rematch_returns_to_lobby(harness):
    players, match = play_to_results(harness)
    host = players[0]
    room = harness.room(host)
    host.send({"type": "rematch"})
    result = harness.collect(players)
    assert room.phase == "lobby"
    assert room.match is None
    assert room.host == host.player_id
    for player in players:
        events, view = result[player.player_id]
        assert events == []
        assert view["phase"] == "lobby"
        assert view["match"] is None
        assert member_ids(view) == [p.player_id for p in players]
        assert view["host"] == host.player_id
    info = harness.client.get(f"/api/rooms/{host.code}").json()
    assert info == {"code": host.code, "exists": True, "joinable": True, "player_count": 3}
    host.send({"type": "start"})
    harness.collect(players)
    assert room.phase == "playing"
    assert room.match is not None
    assert room.match is not match
    assert room.match.seats == [p.player_id for p in players]


def test_rematch_keeps_settings(harness):
    players = harness.lobby(3)
    host = players[0]
    host.send({"type": "settings", "turn_timer": 60})
    harness.collect(players)
    harness.start(players)
    run_match(harness, players)
    host.send({"type": "rematch"})
    result = harness.collect(players)
    for player in players:
        assert result[player.player_id][1]["settings"] == {"turn_timer": 60}
