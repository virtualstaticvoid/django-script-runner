import argparse

if __name__ == "__django_script__":
    parser = argparse.ArgumentParser(description="Options script help")
    parser.add_argument("name")
    parser.add_argument("--count", type=int, default=1)
    options = parser.parse_args()
    print(options.name * options.count)
