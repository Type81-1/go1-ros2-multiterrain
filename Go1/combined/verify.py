"""Validate this run with the same limits as the batch tests."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "Go1-ros-test"))
from verify_all import check
folder = Path(sys.argv[1]) if len(sys.argv)>1 else Path('.')
if folder.resolve()==Path(__file__).parent.resolve() and not (folder/'states.csv').is_file():
    sys.exit("Missing states.csv")
check('combined', folder/'pose.csv',folder/'feet.csv',None,stairs_first=True)
print('PASS')
