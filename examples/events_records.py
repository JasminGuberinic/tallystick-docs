"""Log events against the records they describe.

Every record has an id; the events mention it somewhere inside a free-text
message, written in lower case, and are logged within a few seconds of the
record's creation time. Several events may belong to one record. An event
that mentions an id a day later is a different story and must not link.

Run: python examples/events_records.py
"""

from __future__ import annotations

import pandas as pd

import tallystick as ts


def build_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Six events and three records."""
    events = pd.DataFrame(
        {
            "event_id": ["ev1", "ev2", "ev3", "ev4", "ev5", "ev6"],
            "logged_at": pd.to_datetime(
                [
                    "2025-06-01 10:00:01",
                    "2025-06-01 10:00:03",
                    "2025-06-01 10:05:00",
                    "2025-06-01 11:30:02",
                    "2025-06-02 11:30:00",  # a day later: unrelated
                    "2025-06-01 11:30:04",
                ]
            ),
            "message": [
                "created record 3fa9c2d1 for client",
                "validated record 3fa9c2d1 (ok)",
                "user 77bb01e2 signed in",
                "payload stored id=9c0e4b7a",
                "retry of 9c0e4b7a from archive",
                "id=9c0e4b7a indexed",
            ],
        }
    )
    records = pd.DataFrame(
        {
            "record_id": ["3FA9C2D1", "9C0E4B7A", "51D0AA36"],
            "created_at": pd.to_datetime(
                ["2025-06-01 10:00:00", "2025-06-01 11:30:00", "2025-06-01 12:00:00"]
            ),
        }
    )
    return events, records


def main() -> None:
    events, records = build_data()
    spec = ts.Spec(
        [
            ts.Key(
                name="id",
                left="message",
                right="record_id",
                # an id is any 8-character run of letters and digits in the message
                tokens=ts.Tokens(split=r"[^0-9A-Za-z]+", min_len=8, require_digit=False),
            ),
            ts.Time(name="when", left="logged_at", right="created_at", window="5s"),
        ],
        left_id="event_id",
    )
    # Several events per record, no quantity to balance.
    plan = ts.Plan(spec).groups(relate_on="id", balance="off", max_group=8)
    result = plan.run(events, records)

    print(result.summary())
    print()
    for link in result.links:
        record = records.loc[list(link.right), "record_id"].tolist()
        print(f"{record} <- {sorted(link.left)}  ({link.confidence}: {link.reason})")
    print()
    print("events not linked:", sorted(result.unmatched_left["event_id"]))
    print("records without events:", list(result.unmatched_right["record_id"]))
    print(
        "why ev5 stayed open:",
        result.unmatched_left.set_index("event_id").loc["ev5", "unmatched_reason"],
    )


if __name__ == "__main__":
    main()
