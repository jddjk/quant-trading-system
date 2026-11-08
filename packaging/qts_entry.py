"""Executable entry point (PyInstaller)."""
import multiprocessing
import sys
import traceback

if __name__ == "__main__":
    multiprocessing.freeze_support()
    double_clicked = len(sys.argv) == 1
    try:
        from qts.__main__ import main
        main()
    except KeyboardInterrupt:
        sys.exit(130)
    except SystemExit:
        raise
    except Exception:
        traceback.print_exc()
        if double_clicked:
            input("\nAn error occurred. Press Enter to close...")
        sys.exit(1)
