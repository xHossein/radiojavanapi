from radiojavanapi.constants import BROWSE_PAGE_SIZE, DEFAULT_MAX_BROWSE_PAGES
from radiojavanapi.exceptions import BrowsePaginationError, BrowseResponseError
from radiojavanapi.mixins.album import AlbumMixin
from radiojavanapi.mixins.artist import ArtistMixin
from radiojavanapi.models import (
                    Album, Artist, Podcast, Song, Story, Video
                    )
from radiojavanapi.extractors import (
            extract_song, extract_podcast,
            extract_story, extract_video,
            )

from typing import Dict, List

class BrowseMixin(ArtistMixin, AlbumMixin):
    def __browse_extractor__(self, endpoint, kind):
        if kind == 'albums':
            return self.get_album_by_id
        elif endpoint == "mp3s":
            return extract_song
        elif endpoint == "videos":
            return extract_video
        elif endpoint == "podcasts":
            return extract_podcast

    def __browse_page__(self, endpoint, kind, page):
        """Fetch one page and return the extracted items for it."""
        response = self.private_request(endpoint,
                    params=f'url={endpoint}&type={kind}&page={page}').json()

        if not isinstance(response, list):
            raise BrowseResponseError(
                f"Browse endpoint '{endpoint}' (kind={kind}, page={page}) returned "
                f"{type(response).__name__}, expected a list.")

        extractor = self.__browse_extractor__(endpoint, kind)
        return [extractor(item['id'] if kind == 'albums' else item) for item in response]

    def browse_page(self, endpoint, kind, page=1):
        """
        Fetch a single browse page without walking the whole listing.

        Arguments
        ----------
            endpoint: Browse endpoint ('mp3s', 'videos' or 'podcasts')
            kind: Listing kind (e.g. 'trending', 'popular', 'latest')
            page: 1-based page number

        Returns
        -------
            dict: {'items': [...], 'page': page, 'has_more': bool}
        """
        if page < 1:
            raise ValueError("page must be 1 or greater")

        items = self.__browse_page__(endpoint, kind, page)
        return {
            'items': items,
            'page': page,
            'has_more': len(items) >= BROWSE_PAGE_SIZE,
        }

    def __browse_req__(self, endpoint, kind, max_pages=None):
        max_pages = DEFAULT_MAX_BROWSE_PAGES if max_pages is None else max_pages

        page, items = 1, []
        while True:
            if page > max_pages:
                raise BrowsePaginationError(
                    f"Browse listing '{endpoint}' (kind={kind}) exceeded "
                    f"max_pages={max_pages} without ending.")

            page_items = self.__browse_page__(endpoint, kind, page)
            items.extend(page_items)

            if len(page_items) < BROWSE_PAGE_SIZE:
                return items

            page += 1

    def get_latest_stories(self) -> List[Story]:
        """Get list of latest stories"""
        response = self.private_request('selfies_browse',
                        params='url=selfies_browse').json()
        return [extract_story(story) for story in response] 
    
    def get_trending_songs(self) -> List[Song]:
        """Get list of trending songs"""
        return self.__browse_req__('mp3s','trending')
    
    def get_popular_songs(self) -> List[Song]:
        """Get list of popular songs"""
        return self.__browse_req__('mp3s','popular')

    def get_featured_songs(self) -> List[Song]:
        """Get list of featured songs"""
        return self.__browse_req__('mp3s','featured')
    
    def get_latest_albums(self) -> List[Album]:
        """Get list of latest albums"""
        return self.__browse_req__('mp3s','albums')

    def get_trending_videos(self) -> List[Video]:
        """Get list of trending videos"""
        return self.__browse_req__('videos','trending')

    def get_popular_videos(self) -> List[Video]:
        """Get list of popular videos"""
        return self.__browse_req__('videos','popular')

    def get_featured_videos(self) -> List[Video]:
        """Get list of featured videos"""
        return self.__browse_req__('videos','featured')

    def get_latest_videos(self) -> List[Video]:
        """Get list of latest videos"""
        return self.__browse_req__('videos','latest')

    def get_popular_podcasts(self) -> List[Podcast]:
        """Get list of popular podcasts"""
        return self.__browse_req__('podcasts','popular')

    def get_featured_podcasts(self) -> List[Podcast]:
        """Get list of featured podcasts"""
        return self.__browse_req__('podcasts','featured')

    def get_talk_podcasts(self) -> List[Podcast]:
        """Get list of talk podcasts"""
        return self.__browse_req__('podcasts','talk')

    def get_shows_podcasts(self) -> List[Podcast]:
        """Get list of shows podcasts"""
        return self.__browse_req__('podcasts','shows')

    def get_tv_stream(self) -> str:
        """Get RJ tv stream link"""
        return self.private_request('app_config').json()['config']['tv']['hls']