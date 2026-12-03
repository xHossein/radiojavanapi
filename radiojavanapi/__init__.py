import json
from radiojavanapi.constants import BASE_HEADERS
from radiojavanapi.exceptions import ClientLoginRequired, SessionExpired
from radiojavanapi.mixins.song import SongMixin
from radiojavanapi.mixins.album import AlbumMixin
from radiojavanapi.mixins.story import StoryMixin
from radiojavanapi.mixins.browse import BrowseMixin
from radiojavanapi.mixins.playlist import MusicPlayListMixin, VideoPlayListMixin
from radiojavanapi.mixins.podcast import PodcastMixin
from radiojavanapi.mixins.video import VideoMixin
from radiojavanapi.mixins.account import AccountMixin

class Client(
            AccountMixin,
            VideoMixin,
            SongMixin,
            PodcastMixin,
            BrowseMixin,
            VideoPlayListMixin,
            MusicPlayListMixin,
            StoryMixin,
            AlbumMixin
            ):
    """
    Class used to access all features, this is the only class that
    needs to be imported (along with the exceptions)
    """

    def __init__(self, timeout=None) -> None:
        """
        Create a Client.

        Arguments
        ----------
            timeout [optional]:
                Timeout in seconds for every request. Either a number
                (applies to connect and read) or a (connect, read) tuple.
                Defaults to `radiojavanapi.constants.DEFAULT_TIMEOUT`.

        """
        super().__init__(timeout=timeout)

    def set_proxy(self, proxy:dict) -> None:
        assert isinstance(proxy, dict), f'Proxy must been Dict, but now "{proxy}" ({type(proxy)})'
        self.private.proxies = self.proxy = proxy

    def unset_proxy(self) -> None:
        self.private.proxies = self.proxy = None
        
    def export_session(self) -> dict:
        """
        Return the current session as a plain dict.

        Returns
        -------
            dict: {'cookie': str | None, 'email': str | None}

        """
        return {'cookie': self.cookie, 'email': self.email}

    def load_session_data(self, data: dict) -> bool:
        """
        Restore a session previously produced by `export_session()`.

        Arguments
        ----------
            data: dict with 'cookie' and 'email' keys

        Returns
        -------
            bool: True once the session is restored

        """
        cookie = data.get('cookie')
        if not cookie:
            raise ValueError("session data must contain a non-empty 'cookie'")

        self.private.cookies.clear()
        self.private.headers.update(dict(BASE_HEADERS))
        self.password = None
        self.cookie = cookie
        self.email = data.get('email')
        self.private.headers.update({'Cookie': cookie})
        self.authorized = True
        return True

    def validate_session(self) -> bool:
        """
        Check whether the current session is still accepted by RadioJavan.

        Returns
        -------
            bool: True if the session is valid

        """
        if not self.authorized:
            raise ClientLoginRequired("to use this method, you need to login first.")

        try:
            self.private_request('user_profile', need_login=True)
        except SessionExpired:
            self._clear_session()
            return False
        return True

    def _clear_session(self) -> None:
        """Forget the current session and its cookie."""
        self.private.cookies.clear()
        self.private.headers.pop('Cookie', None)
        self.authorized = False
        self.cookie = None
        self.email = None
        self.password = None

    def save_session(self, path: str) -> bool:
        with open(path, 'w') as wf:
            json.dump(self.export_session(), wf, indent=4)
        return True

    def load_session(self, path: str) -> bool:
        with open(path, 'r') as rf:
            return self.load_session_data(json.load(rf))