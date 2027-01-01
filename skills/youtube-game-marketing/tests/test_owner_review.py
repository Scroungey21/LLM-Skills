"""No real microphone, cloud API, saved developer voice, or game is needed."""
import sys, tempfile, unittest, wave, math, struct
from types import SimpleNamespace
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import recorder as app
import review_take as gate
from voice_audio import wav_info,render,profiles,save,read,digest
class OwnerReview(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.p=self.root/app.fresh();self.p.mkdir()
        self.src=self.p/'original.wav'
        with wave.open(str(self.src),'wb') as w:
            w.setparams((1,2,48000,0,'NONE','not compressed'))
            w.writeframes(b''.join(struct.pack('<h',int(2600*math.sin(i*.02))) for i in range(48000)))
        self.brief=app.parse_brief(dict(channel='Fixture',edition='Windows',episode='test1',title='Test',theme='Control',
                language='en',mode='own',game='Example'))
        save(self.p/'take.json',dict(state='review',brief=self.brief))
        save(self.p/'timing.json',[])
        self.b=dict(transcript='A quiet passage.',notes='',profile='original',visual='plain')
        self.item=gate.candidate(self.b,self.p,self.src)
        self.k=app.fresh()
        self.record=gate.request_review(self.root,self.k,self.item,self.src,[])
        self.review=read(self.root/self.k/'reply-template.json')
        self.review.update(summary='Protocol fixture only',decision='agree')
    def accept_fixture(self):
        self.review.update(checks=dict.fromkeys(gate.CHECKS,True))
        save(self.root/'reply.json',self.review)
        gate.respond(self.root/self.k,self.root/'reply.json')
    def test_editor_must_check(self):
        with self.assertRaises(ValueError):gate.check_reply(self.record,self.review)
        with self.assertRaises(ValueError):gate.approve(self.root,self.k,self.item)
    def test_owner_needed(self):
        self.accept_fixture();h=gate.approve(self.root,self.k,self.item)
        with self.assertRaises(ValueError):
            app.create_handoff(self.p,self.root,'original','Test','',False,'plain',self.k,h)
    def test_new_text_sound_visual_and_take_reset(self):
        self.accept_fixture()
        for k,v in [('transcript','edited'),('visual','game'),('notes','later'),('profile','lower'),('take','second')]:
            with self.assertRaises(ValueError):gate.approve(self.root,self.k,dict(self.item,**{k:v}))
    def test_retake_cannot_pass(self):
        self.review.update(checks=dict.fromkeys(gate.CHECKS,True),spoken_change_needed=True)
        with self.assertRaises(ValueError):gate.check_reply(self.record,self.review)
    def test_voice_byte_change(self):
        self.accept_fixture()
        (self.root/self.k/'audition.wav').write_bytes(b'altered fixture')
        with self.assertRaises(ValueError):gate.approve(self.root,self.k,self.item)
    def test_channel_scoping(self):
        for field in ('game','edition','episode','channel'):
            self.assertNotEqual(app.take_key(self.brief),app.take_key(dict(self.brief,**{field:'other'})))
    def test_audio_and_timing(self):
        h=digest(self.src)
        for k in profiles():self.assertEqual(wav_info(render(self.src,k))['samples'],48000)
        self.assertEqual(h,digest(self.src))
    def test_no_private_echo(self):
        findings=gate.audit('My address is private. Contact qa@example.invalid',[])
        self.assertGreater(len(findings),1)
        self.assertNotIn('qa@example.invalid',' '.join(findings))
    def test_path_and_topic(self):
        for field,invalid in [('episode','../save'),('channel',''),('theme','')]:
            with self.assertRaises(ValueError):app.parse_brief(dict(self.brief,**{field:invalid}))
if __name__=='__main__':unittest.main()
