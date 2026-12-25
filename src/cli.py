import argparse
from .collector import collect
from .exporter import export_all
from .importer import import_dataset

def main():
    parser = argparse.ArgumentParser(description="Ather Perfume Intelligence")
    parser.add_argument("command", choices=["collect", "import", "export"])
    parser.add_argument("--file", help="CSV or JSON dataset path for import")
    args = parser.parse_args()
    if args.command == "collect":
        print(collect())
    elif args.command == "import":
        if not args.file:
            parser.error("import requires --file PATH")
        print(import_dataset(args.file))
    else:
        print({"exported_rows": export_all()})

if __name__ == "__main__":
    main()
