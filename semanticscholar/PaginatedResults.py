from typing import Any, Union, List
from urllib.parse import quote_plus

from semanticscholar._utils import _run_async
from semanticscholar.ApiRequester import ApiRequester
from semanticscholar.SemanticScholarException import NoMorePagesException


class PaginatedResults:
    '''
    This class abstracts paginated results from API search.
    You can just iterate over results regardless of the number of pages.
    '''

    def __init__(
                self,
                requester: ApiRequester,
                data_type: Any,
                url: str,
                query: Union[str, dict] = None,
                fields: str = None,
                limit: int = None,
                headers: dict = None,
                max_results: int = 10000
            ) -> None:

        self._requester = requester
        self._data_type = data_type
        self._url = url
        self._query = query
        self._fields = fields
        self._limit = limit
        self._headers = headers
        self._max_results = max_results

        self._data = []
        self._total = 0
        self._offset = 0 - self._limit
        self._next = 0
        self._parameters = ''
        self._items = []
        self._continuation_token = None

    @classmethod
    async def create(
                cls,
                *args,
                **kwargs
            ):

        obj = cls(
            *args,
            **kwargs
        )
        await obj._async_get_next_page()

        return obj

    @property
    def total(self) -> int:
        '''
        Represents the total number of results in the query across all pages.
        From the official docs: "Because of the subtleties of finding partial
        phrase matches in different parts of the document, be cautious about
        interpreting the total field as a count of documents containing any
        particular word in the query."

        :type: :class:`int`
        '''
        return self._total

    @property
    def offset(self) -> int:
        '''
        The position of the first item in the current page.

        :type: :class:`int`
        '''
        return self._offset

    @property
    def next(self) -> int:
        '''
        The position of the first item in the next page.

        :type: :class:`int`
        '''
        return self._next

    @property
    def items(self) -> list:
        '''
        Accumulated items across all fetched pages of results up to the
        current page.

        :type: :class:`list`
        '''
        return self._items

    @property
    def raw_data(self) -> List[dict]:
        '''
        The data from the current page of results in its original JSON
        structure, represented as a `list` of `dict`.

        :type: :class:`List` of :class:`dict`
        '''
        return self._data

    def __iter__(self) -> Any:
        yield from self._items
        while self._has_next_page():
            yield from self._get_next_page()

    async def __aiter__(self) -> Any:
        for item in self._items:
            yield item
        while self._has_next_page():
            for item in await self._async_get_next_page():
                yield item

    def __len__(self) -> int:
        return len(self._items)

    def __getitem__(self, key: int) -> Any:
        return self._items[key]

    def _has_next_page(self) -> bool:
        has_token = self._continuation_token is not None
        next_page_offset = self._offset + self._limit
        has_more_results = next_page_offset == self._next or has_token
        is_under_limit = next_page_offset < (self._max_results - 1)
        return has_more_results and is_under_limit

    async def _request_data(self) -> Union[dict, List[dict]]:
        return await self._requester.get_data_async(
            self._url,
            self._parameters,
            self._headers
        )

    async def _async_get_next_page(self) -> Union[dict, List[dict]]:

        if not self._has_next_page():
            raise NoMorePagesException('No more pages to fetch.')
        
        self._build_params()

        results = await self._request_data()

        return self._update_params(results)

    def _get_next_page(self) -> list:

        if not self._has_next_page():
            raise NoMorePagesException('No more pages to fetch.')

        self._build_params()

        results = _run_async(self._request_data())

        return self._update_params(results)

    def _build_params(self) -> None:

        fields = ','.join(self._fields)
        offset = self._offset + self._limit
        if offset + self._limit == 10000:
            self._limit -= 1

        if isinstance(self._query, dict):
            self._parameters = self._query.copy()
            if self._continuation_token:
                self._parameters['token'] = self._continuation_token
            self._parameters.update(
                fields=fields, offset=offset, limit=self._limit)
            return

        # Preserve callers supplying a preformatted query string.
        self._parameters = f'query={self._query}' if self._query else ''
        if self._continuation_token:
            self._parameters += f'&token={quote_plus(self._continuation_token)}'
        self._parameters += f'&fields={fields}&offset={offset}&limit={self._limit}'

    def _update_params(self, results: Union[dict, List[dict]]) -> list:

        result_items = []

        if 'data' in results:

            self._data = results['data']
            self._total = results['total'] if 'total' in results else 0
            self._offset = results['offset'] if 'offset' in results else 0
            self._next = results['next'] if 'next' in results else 0
            self._continuation_token = results['token'] if 'token' in results else None

            for item in results['data']:
                result_items.append(self._data_type(item))

            self._items += result_items

        return result_items

    def next_page(self) -> None:
        '''
        Fetches the next page of results from the API and updates the current
        items list.
        '''
        self._get_next_page()

    async def async_next_page(self) -> None:
        '''
        Get next results
        '''
        await self._async_get_next_page()
