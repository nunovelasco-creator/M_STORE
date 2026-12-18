import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from stage_dependencies import check_frozen
class FrozenOwnerTests(unittest.TestCase):
    def test_owner_final_dedicated_player_is_blocked(self):
        for cid in ('m-tube-player','m-tube-sabr-player'):
            with self.assertRaises(ValueError):
                check_frozen({'ownerFinalReleases':{'m_tube_v2':{}},'qualifiedDependencyArtifacts':[{'id':cid}]})
    def test_shared_nonplayer_is_not_automatically_approved(self):
        check_frozen({'ownerFinalReleases':{'m_tube_v2':{}},'qualifiedDependencyArtifacts':[{'id':'idrive7-renderd'}]})
