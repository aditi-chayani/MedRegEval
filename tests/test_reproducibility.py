from medregeval.utils.reproducibility import (
    configuration_sha256,
    environment_metadata,
    file_sha256,
    save_json,
)


def test_file_fingerprint(tmp_path):
    path = tmp_path / "example.txt"

    path.write_text(
        "abc",
        encoding="utf-8",
    )

    expected = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"

    assert file_sha256(path) == expected


def test_changed_file_fingerprint(tmp_path):
    path = tmp_path / "example.txt"

    path.write_text("first")

    first = file_sha256(path)

    path.write_text("second")

    second = file_sha256(path)

    assert first != second


def test_configuration_order_independence():
    first = {
        "a": 1,
        "b": 2,
    }

    second = {
        "b": 2,
        "a": 1,
    }

    assert configuration_sha256(first) == configuration_sha256(second)


def test_environment_metadata():
    result = environment_metadata()

    assert "python_version" in result

    assert "dependencies" in result


def test_save_json(tmp_path):
    path = save_json(
        {"status": "completed"},
        tmp_path / "metadata.json",
    )

    assert path.exists()
