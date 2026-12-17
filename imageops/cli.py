import argparse
import json

from . import transform


def main():
    parser = argparse.ArgumentParser(description="Redimensionamento e escala de cinza")
    parser.add_argument("source")
    parser.add_argument("destination")
    parser.add_argument("--size", type=int, default=512)
    parser.add_argument("--grayscale", action="store_true")
    args = parser.parse_args()
    print(json.dumps(transform(args.source, args.destination, args.size, args.grayscale)))


if __name__ == "__main__":
    main()
