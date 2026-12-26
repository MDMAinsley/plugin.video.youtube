import ast,json
from pathlib import Path
import types,unittest
from unittest.mock import Mock
ROOT=Path(__file__).resolve().parents[1]

def load_node(relative,name,scope):
    node=next(n for n in ast.parse((ROOT/relative).read_text(encoding='utf-8')).body if getattr(n,'name',None)==name)
    exec(compile(ast.Module(body=[node],type_ignores=[]),relative,'exec'),scope)
    return scope[name]

class TrailerMonitorTests(unittest.TestCase):
    def setUp(self):
        self.worker=Mock()
        scope=dict(json=json,xbmc=types.SimpleNamespace(Player=type('Player',(),{})),logging=Mock(),PlayerMonitorThread=self.worker,
                   PLAY_USING='using',BUSY_FLAG='busy',PLAYER_DATA='data',TRAKT_PAUSE_FLAG='pause')
        cls=load_node('resources/lib/youtube_plugin/kodion/monitors/player_monitor.py','PlayerMonitor',scope)
        self.player=object.__new__(cls)
        self.ui=Mock();self.ui.get_property.return_value=False;self.ui.busy_dialog_active.return_value=False
        self.player._ui=self.ui;self.player._provider=Mock();self.player._context=Mock();self.player._monitor=Mock()
        self.player.cleanup_threads=Mock();self.player.threads=[]
        self.player.getTime=Mock(return_value=1);self.player.getTotalTime=Mock(return_value=60)
        self.flag=load_node('resources/lib/youtube_plugin/youtube/helper/yt_play.py','_is_mdm_trailer',dict(string_type=str))

    def data(self,**extra):
        result=dict(mdm_trailer=True,use_remote_history=False,use_local_history=False,seek_time=0,start_time=0,end_time=0)
        result.update(extra);self.ui.pop_property.return_value=result

    def test_flix_private_trailer_creates_no_worker_to_join_at_stop(self):
        self.data();self.player.onAVStarted()
        self.worker.assert_not_called();self.assertEqual(self.player.threads,[])
        self.player.onPlayBackStopped()
        self.ui.clear_property.assert_any_call('pause',raw=True)

    def test_ordinary_youtube_video_keeps_its_worker(self):
        self.data(mdm_trailer=False);self.player.onAVStarted()
        self.worker.assert_called_once();self.assertEqual(len(self.player.threads),1)

    def test_history_enabled_request_cannot_skip_the_worker(self):
        for field in ('use_remote_history','use_local_history'):
            with self.subTest(field=field):
                self.worker.reset_mock();self.player.threads=[];self.data(**{field:True})
                self.player.onAVStarted();self.worker.assert_called_once()

    def test_marker_requires_incognito_valid_uuid_and_no_seek_offsets(self):
        self.assertTrue(self.flag({'mdm_request':'a'*32},True,0,0,0))
        for params,incognito,seek,start,end in [({},True,0,0,0),({'mdm_request':'a'*32},False,0,0,0),({'mdm_request':'g'*32},True,0,0,0),({'mdm_request':'a'*31},True,0,0,0),({'mdm_request':'a'*32},True,2,0,0),({'mdm_request':'a'*32},True,0,2,0),({'mdm_request':'a'*32},True,0,0,2)]:
            self.assertFalse(self.flag(params,incognito,seek,start,end))

if __name__=='__main__':unittest.main()
