"""v20c explicit profile selector; retain audited transport and singleton locks."""
import contextlib
import io
import json
from pathlib import Path
import sys

sys.path.insert(0,'scripts/v16')
import remote
sys.path.insert(0,'src')
from sonic_panel.kaggle_accounts import authenticate

ACCOUNTS=('aajayagh', 'lquangnhtt', 'sirvesta128', 'mnhcutephoomaique', 'vientaifjs', 'tietietie', 'cementtttt', 'tnpham1710', 'vanthinhh', 'annguynvn9205')

class Session(remote.Session):
    def __init__(self,account,*args,**kwargs):
        assert account in ACCOUNTS
        profiles=json.loads((Path.home()/'.config/sc203/kaggle-profiles.json').read_text())
        token=profiles['accounts'][account]['token_file']
        assert Path(token).name==token
        remote.PROFILES={account:token}
        super().__init__(account,*args,**kwargs)
        try:
            self.operation='v20c_verify_explicit_profile_identity'
            with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                self.api=authenticate(account)
            self.api.with_retry=lambda fn,*a,**kw:fn
        except BaseException:
            self.close()
            raise
