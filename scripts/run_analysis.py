"""Thin wrapper so the analysis can be run as a plain Python script."""

from tsdaip.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
