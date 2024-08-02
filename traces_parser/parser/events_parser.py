import json
from collections.abc import Iterable
from dataclasses import dataclass

from traces_parser.datatypes.hexstring import HexString
from traces_parser.utils.mnemonics import name_to_opcode


@dataclass(frozen=True)
class TraceEvent:
    pc: int
    op: int
    stack: list[HexString]
    depth: int
    memory: HexString | None = None


def parse_events_eip3155(lines: Iterable[str]) -> Iterable[TraceEvent]:
    for line in lines:
        obj = json.loads(line)
        if "pc" not in obj:
            continue
        memory = None
        if "memory" in obj:
            memory = HexString(obj["memory"])
        yield TraceEvent(
            pc=obj["pc"],
            op=obj["op"],
            stack=[HexString(val).as_size(32) for val in reversed(obj["stack"])],
            memory=memory,
            depth=obj["depth"],
        )


def parse_events_struct_logs(struct_logs: Iterable[dict]) -> Iterable[TraceEvent]:
    for step in struct_logs:
        if "pc" not in step:
            continue
        memory = None
        if "memory" in step:
            memory = HexString("".join(step["memory"]))
        yield TraceEvent(
            pc=step["pc"],
            op=name_to_opcode(step["op"]),  # type: ignore
            stack=[HexString(val).as_size(32) for val in reversed(step["stack"])],
            memory=memory,
            depth=step["depth"],
        )
