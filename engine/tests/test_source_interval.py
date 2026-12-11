import unittest
from footage.config import load_profile
from footage.metadata import filter_metadata

class SourceIntervalTests(unittest.TestCase):
    def decision(self, **options):
        candidate=dict(source_id='test:lamp',duration=18.266667,width=1080,height=1920,tags='street lamp',description='',ai_flag=False)
        shot=dict(required_duration=21.108345,search_queries=['street lamp'])
        return filter_metadata(candidate,shot,load_profile(),source_options=options)['reasons']

    def test_slower_reviewed_video_fits_but_full_speed_does_not(self):
        self.assertNotIn('insufficient_duration',self.decision(speed=.85))
        self.assertIn('insufficient_duration',self.decision())

    def test_start_offset_and_faster_playback_cannot_overrun_source(self):
        self.assertIn('insufficient_duration',self.decision(speed=.85,in_point=1.))
        self.assertIn('insufficient_duration',self.decision(speed=1.1))

    def test_invalid_source_options_are_rejected(self):
        for options in [dict(speed=0),dict(speed=-1),dict(speed=float('nan')),dict(in_point=-1)]:
            self.assertIn('invalid_source_interval',self.decision(**options))
