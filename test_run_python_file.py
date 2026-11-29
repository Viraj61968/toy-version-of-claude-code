from functions.run_python_file import run_python_file


def test():
    cases = [
        ('run_python_file("calculator", "main.py")', ("calculator", "main.py")),
        (
            'run_python_file("calculator", "main.py", ["3 + 5"])',
            ("calculator", "main.py", ["3 + 5"]),
        ),
        ('run_python_file("calculator", "tests.py")', ("calculator", "tests.py")),
        (
            'run_python_file("calculator", "../main.py")',
            ("calculator", "../main.py"),
        ),
        (
            'run_python_file("calculator", "nonexistent.py")',
            ("calculator", "nonexistent.py"),
        ),
        ('run_python_file("calculator", "lorem.txt")', ("calculator", "lorem.txt")),
    ]

    for label, call_args in cases:
        print(f"Result for {label}:")
        print(run_python_file(*call_args))
        print()


if __name__ == "__main__":
    test()
