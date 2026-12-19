
from src.infrastructure.logging import log_execution

def test_log_execution_prints_messages(capsys):#capsys is a pytest fixture that captures console output during test execution
    @log_execution
    def example_function():
        return "success"

    example_function()

    captured = capsys.readouterr()

    assert captured.out == (
        "Starting: example_function\n"
        "Finished: example_function\n"
    )


def test_log_execution_returns_original_result():
    @log_execution
    def example_function(): #pytest surpresses the output of print statements in the terminal
        return "success"

    result = example_function()

    assert result == "success"


def test_log_execution_passes_arguments():
    @log_execution
    def add(a, b):
        return a + b

    result = add(5, 3)

    assert result == 8
