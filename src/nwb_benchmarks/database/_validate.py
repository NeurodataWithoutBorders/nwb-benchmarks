import json
import pathlib

from ._models import Environment, Machine, Results
from ..setup._configure_machine import get_machine_file_checksum
from ..utils import get_dictionary_checksum


def validate_record(file_path: pathlib.Path) -> None:
    """
    Check one results, machine or environment file, and raise an error that says what is wrong with it.

    The file must be in a folder named `results`, `machines` or `environments`, next to the other two.
    """
    folder = file_path.parent
    dataclasses = {"results": Results, "machines": Machine, "environments": Environment}
    if folder.name not in dataclasses:
        raise ValueError(f"is not in one of the folders {', '.join(dataclasses)}")

    record = dataclasses[folder.name].safe_load_from_json(file_path=file_path)
    if record is None:
        raise ValueError("is skipped by the analysis: its version is too old or its structure is unknown")
    record.to_dataframe()  # The next step of the analysis, which fails for values of mixed types

    with file_path.open(mode="r") as file_stream:
        content = json.load(fp=file_stream)

    if folder.name == "results":
        if not record.results:
            raise ValueError("holds no results")
        for kind in ("environment", "machine"):
            reference = f"{kind}s/{kind}-{content[f'{kind}_id']}.json"
            if not (folder.parent / reference).exists():
                raise ValueError(f"refers to {reference}, which does not exist")
        return

    get_checksum = get_machine_file_checksum if folder.name == "machines" else get_dictionary_checksum
    expected_name = f"{folder.name.removesuffix('s')}-{get_checksum(content)}.json"
    if file_path.name != expected_name:
        raise ValueError(f"should be named {expected_name}, after the checksum of its content")
    if folder.name == "environments" and not hasattr(record, "pynwb"):
        raise ValueError("does not list pynwb, so the benchmarks did not run in this environment")
