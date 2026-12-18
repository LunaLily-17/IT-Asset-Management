"""Lab 8: make every numbered TSL frame an independently selectable case."""
import re
from pathlib import Path


def generated(issue, stem):
    path = Path(__file__).resolve().parents[4] / "docs/testing" / f"issue-{issue}" / f"{stem}.tsl"
    blocks = re.split(r"Test Case\s+", path.read_text())[1:]
    if not blocks:
        raise ValueError(f"No generated frames in {path}")

    def decorate(cls):
        for index, block in enumerate(blocks, 1):
            choices = dict(re.findall(r"^ +([A-Za-z]+) +: +(.+)$", block, re.M))
            if int(block.split()[0]) != index or not choices:
                raise ValueError(f"Malformed frame {index} in {path}")

            def execute(self, frame=choices):
                self.check_frame(frame)

            name = f"test_{stem}_frame_{index:03d}"
            execute.__name__ = name
            execute.__doc__ = str(choices)
            setattr(cls, name, execute)
        return cls
    return decorate
