"""
Quick log viewer script.

Usage:
    python view_logs.py              # Interactive mode
    python view_logs.py --summary    # Show summary
    python view_logs.py --errors     # Show errors only
"""

import sys
from src.utils.log_viewer import LogViewer, interactive_viewer

if __name__ == "__main__":
    if len(sys.argv) > 1:
        viewer = LogViewer()
        
        if sys.argv[1] == "--summary":
            viewer.display_summary()
        elif sys.argv[1] == "--errors":
            viewer.display_errors()
        elif sys.argv[1] == "--recent":
            count = int(sys.argv[2]) if len(sys.argv) > 2 else 10
            viewer.display_recent_events(count)
        else:
            print("Usage: python view_logs.py [--summary|--errors|--recent]")
    else:
        interactive_viewer()
