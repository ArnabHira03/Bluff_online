from __future__ import annotations

from typing import TYPE_CHECKING, Any

from bluff.engine import Card, Match, Rank

if TYPE_CHECKING:
    from .rooms import Room

RANK_ORDER = {rank: index for index, rank in enumerate(Rank)}


def card_json(card: Card) -> dict[str, Any]:
    return {
        "id": card.id,
        "rank": None if card.rank is None else str(card.rank),
        "suit": None if card.suit is None else str(card.suit),
    }


def hand_sort_key(card: Card) -> tuple[int, int]:
    return (len(RANK_ORDER) if card.rank is None else RANK_ORDER[card.rank], card.id)


def sorted_hand(cards: list[Card]) -> list[dict[str, Any]]:
    return [card_json(card) for card in sorted(cards, key=hand_sort_key)]


def seat_status(match: Match, player: str) -> str:
    if player in match.leavers:
        return "leaver"
    if player in match.finished:
        return "finished"
    if player == match.pending:
        return "pending"
    return "active"


def seat_place(match: Match, player: str) -> int | None:
    if player in match.finished:
        return match.finished.index(player) + 1
    return None


def seconds_left(deadline: float, now: float) -> float:
    return round(max(0.0, deadline - now), 1)


def pause_json(room: Room, recipient: str, now: float) -> dict[str, Any] | None:
    pause = room.pause
    if pause is None:
        return None
    reveal = dict(pause.reveal)
    reveal["cards"] = [dict(card) for card in pause.reveal["cards"]]
    review_cards = None
    if pause.kind == "review" and pause.taker == recipient:
        review_cards = [card_json(card) for card in pause.cards]
    return {
        "kind": pause.kind,
        "ends_in": seconds_left(pause.deadline, now),
        "reveal": reveal,
        "reviewer": pause.reviewer,
        "review_cards": review_cards,
    }


def turn_ends_in(room: Room, match: Match, now: float) -> float | None:
    if room.pause is not None or match.is_over or room.turn_deadline is None:
        return None
    return seconds_left(room.turn_deadline, now)


def match_json(room: Room, match: Match, recipient: str, now: float) -> dict[str, Any]:
    connected = {member.player_id for member in room.members if member.connected}
    seats = [
        {
            "player_id": player,
            "nickname": room.seat_names.get(player, ""),
            "card_count": len(match.hands.get(player, [])),
            "connected": player in connected,
            "status": seat_status(match, player),
            "place": seat_place(match, player),
        }
        for player in match.seats
    ]
    ranking = None
    if match.is_over:
        ranking = [
            {
                "player_id": standing.player,
                "nickname": room.seat_names.get(standing.player, ""),
                "result": standing.result,
                "place": standing.place,
            }
            for standing in match.ranking()
        ]
    return {
        "seats": seats,
        "lead": match.lead,
        "turn": match.turn,
        "challenge_right": match.challenge_right,
        "last_placer": match.last_placer,
        "round_rank": None if match.round_rank is None else str(match.round_rank),
        "pile_count": sum(len(play.card_ids) for play in match.pile),
        "claim_log": [dict(entry) for entry in room.claim_log],
        "hand": sorted_hand(match.hands.get(recipient, [])),
        "podium_size": match.podium_size,
        "is_over": match.is_over,
        "ranking": ranking,
        "turn_ends_in": turn_ends_in(room, match, now),
        "pause": pause_json(room, recipient, now),
    }


def build_snapshot(room: Room, recipient: str, now: float) -> dict[str, Any]:
    return {
        "code": room.code,
        "phase": room.phase,
        "host": room.host,
        "settings": dict(room.settings),
        "you": recipient,
        "members": [
            {"player_id": member.player_id, "nickname": member.nickname, "connected": member.connected}
            for member in room.members
        ],
        "match": None if room.match is None else match_json(room, room.match, recipient, now),
    }
