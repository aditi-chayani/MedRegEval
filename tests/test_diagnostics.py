from medregeval.utils.diagnostics import (
    check_dependency,
    run_diagnostics,
)


def test_numpy_available():
    result = check_dependency(
        "numpy",
        "numpy",
    )

    assert result["status"] == "ok"


def test_missing_dependency():
    result = check_dependency(
        "nonexistent-medregeval-test-package",
        "nonexistent_medregeval_test_package",
    )

    assert result["status"] == "missing"


def test_diagnostics_structure():
    result = run_diagnostics()

    assert "python_version" in result

    assert "core_dependencies" in result

    assert "optional_dependencies" in result

    assert isinstance(
        result["healthy"],
        bool,
    )
