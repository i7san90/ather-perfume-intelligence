import argparse
from .collector import collect
from .exporter import export_all

def main():
    parser = argparse.ArgumentParser(description="Ather Perfume Intelligence")
    parser.add_argument("command", choices=["collect", "export"])
    args = parser.parse_args()
    if args.command == "collect":
        print(collect())
    else:
        print({"exported_rows": export_all()})

if __name__ == "__main__":
    main()
