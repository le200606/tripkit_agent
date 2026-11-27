"""Pure route comparison and the fixed Amap v3 endpoint resolver."""
from collections.abc import Mapping
from typing import Literal
import unicodedata

from app.schemas import EndpointResolution, RouteCheck

_UNSET = object()


def normalize_location_text(text: str | None) -> str | None:
    if text is None:
        return None
    return ''.join(unicodedata.normalize('NFKC', text).split()) or None


def _city(text: str | None) -> str | None:
    normalized = normalize_location_text(text)
    return (normalized.removesuffix('市') or None) if normalized else None


def compare_route(
    trip: Mapping[str, str],
    transport_type: Literal['rail', 'flight'],
    origin_resolution: EndpointResolution,
    destination_resolution: EndpointResolution,
    *,
    expected_origin_text: str | None | object = _UNSET,
    expected_destination_text: str | None | object = _UNSET,
) -> RouteCheck:
    """Recompare current trip against evidence, optionally checking current raw text.

    Omitted expected text means the caller has not supplied a freshness check;
    explicit None means the current location was cleared. Source describes the
    supplied evidence, not an assertion that this function queried a provider.
    """
    def result(status, reason, direction=None):
        return RouteCheck(status=status, direction=direction,
                          transport_type=transport_type, origin=origin_resolution,
                          destination=destination_resolution,
                          source='provided_resolution', reason=reason)

    for endpoint, expected in (
        (origin_resolution, expected_origin_text),
        (destination_resolution, expected_destination_text),
    ):
        text = normalize_location_text(endpoint.text)
        if expected is not _UNSET:
            if not text or text != normalize_location_text(expected):
                return result('unknown', '地点证据与当前票面地点不一致或地点已清空')
        if endpoint.state != 'resolved' or not text or not _city(endpoint.city):
            return result('unknown', '地点证据尚未明确解析，或缺少地点原文和城市')

    origin, destination = _city(origin_resolution.city), _city(destination_resolution.city)
    trip_origin, trip_destination = _city(trip.get('origin_city')), _city(trip.get('destination_city'))
    if not trip_origin or not trip_destination:
        return result('unknown', '缺少差旅出发城市或目的城市')

    if transport_type == 'flight' and (
        origin not in (trip_origin, trip_destination)
        or destination not in (trip_origin, trip_destination)
    ):
        return result('unknown', '机场行政城市与任务城市不同，暂不能确定跨城机场的业务归属')

    if ((origin, destination) == (trip_origin, trip_destination)
            and trip.get('outbound_mode') == transport_type):
        return result('matched', '地点与本次往程城市及交通方式对应', 'outbound')
    if ((origin, destination) == (trip_destination, trip_origin)
            and trip.get('return_mode') == transport_type):
        return result('matched', '地点与本次返程城市及交通方式对应', 'return')
    return result('mismatched', '已解析地点路线与本次差旅适用路线或交通方式不符')

# Fixed Amap v3 lookup. Comparison above remains pure and performs no I/O.
import asyncio
import json
import os
from pathlib import Path
import re

import httpx
from dotenv import dotenv_values

_POI_URL = 'https://restapi.amap.com/v3/place/text'
_TYPE_CODES = {'rail': '150200', 'flight': '150104'}
_MUNICIPALITIES = {'北京', '天津', '上海', '重庆'}


def _api_key():
    return os.environ.get('AMAP_API_KEY') or dotenv_values(Path(__file__).resolve().parents[1] / '.env').get('AMAP_API_KEY')


def _unknown_endpoint(text):
    return EndpointResolution(text=text, state='unknown', city=None, poi_id=None)


async def resolve_endpoint_async(client, transport_type, text) -> EndpointResolution:
    """One fixed POI query; provider failures are unknown, programming errors propagate."""
    code = _TYPE_CODES[transport_type]
    normalized = normalize_location_text(text)
    if not normalized or not client.params.get('key'):
        return _unknown_endpoint(text)
    if transport_type == 'flight' and re.fullmatch(r'[A-Za-z]{3}', normalized):
        return _unknown_endpoint(text)
    try:
        response = await client.get(_POI_URL, params={
            'keywords': text, 'types': code, 'page': '1', 'offset': '20',
            'extensions': 'base', 'output': 'JSON',
        })
        response.raise_for_status()
    except (httpx.RequestError, httpx.HTTPStatusError):
        return _unknown_endpoint(text)
    try:
        data = response.json()
    except (json.JSONDecodeError, UnicodeDecodeError):
        return _unknown_endpoint(text)
    if not isinstance(data, dict) or data.get('status') != '1' or not isinstance(data.get('pois'), list):
        return _unknown_endpoint(text)
    candidates = []
    for item in data['pois']:
        if not isinstance(item, dict) or str(item.get('typecode')) != code:
            continue
        name = item.get('name')
        if not isinstance(name, str):
            continue
        name = normalize_location_text(name)
        if not name:
            continue
        # Exactly one optional suffix: never repeatedly remove station characters.
        names_match = name == normalized
        if transport_type == 'rail':
            names_match = names_match or name == normalized + '站' or normalized == name + '站'
            if name.endswith('站站') or normalized.endswith('站站'):
                names_match = False
        if not names_match:
            continue
        city = item.get('cityname')
        city = normalize_location_text(city) if isinstance(city, str) else None
        if not city:
            province = item.get('pname')
            if isinstance(province, str) and _city(province) in _MUNICIPALITIES:
                city = normalize_location_text(province)
        if not _city(city):
            # A name/type match without a city must not be ignored in favour of
            # another result with a known city: its attribution is still unknown.
            return _unknown_endpoint(text)
        candidates.append((city, item.get('id') if isinstance(item.get('id'), str) else None))
    if not candidates or len({_city(city) for city, _ in candidates}) != 1:
        return _unknown_endpoint(text)
    city, poi_id = candidates[0]
    return EndpointResolution(text=text, state='resolved', city=city, poi_id=poi_id)


async def resolve_route_async(
    trip, transport_type, origin, destination, previous=None, *, client_factory=None,
) -> RouteCheck:
    """Resolve changed endpoints concurrently under one 5-second lookup deadline."""
    _TYPE_CODES[transport_type]  # Invalid caller types are programming errors.
    texts = {'origin': origin, 'destination': destination}
    endpoints = {name: _unknown_endpoint(text) for name, text in texts.items()}
    if previous is not None and previous.transport_type == transport_type:
        for name, text in texts.items():
            prior = getattr(previous, name)
            if (prior.state == 'resolved' and _city(prior.city)
                    and normalize_location_text(text)
                    and normalize_location_text(text) == normalize_location_text(prior.text)):
                endpoints[name] = prior.model_copy(update={'text': text})

    def finish(reason=None, source='amap_poi'):
        check = compare_route(trip, transport_type, endpoints['origin'], endpoints['destination'],
                              expected_origin_text=origin, expected_destination_text=destination)
        update = {'source': source}
        if reason is not None:
            update['reason'] = reason
        return check.model_copy(update=update)

    if any(not normalize_location_text(text) for text in texts.values()):
        return finish('地点缺失，未查询地图')
    unresolved = [name for name, value in endpoints.items() if value.state == 'unknown']
    if not unresolved:
        return finish(source=previous.source)
    key = _api_key()
    if not key:
        return finish('未配置地图查询 Key，无法确定地点')
    factory = client_factory or httpx.AsyncClient
    # The single operation deadline owns timeout; avoid per-request timers
    # racing it and obscuring which endpoint exhausted the shared budget.
    async with factory(params={'key': key}, timeout=None) as client:
        tasks = {name: asyncio.create_task(resolve_endpoint_async(client, transport_type, texts[name]))
                 for name in unresolved}
        timed_out = False
        try:
            done, pending = await asyncio.wait(set(tasks.values()), timeout=5.0)
            timed_out = bool(pending)
            for name, task in tasks.items():
                if task in done:
                    endpoints[name] = task.result()
        finally:
            for task in tasks.values():
                if not task.done():
                    task.cancel()
            await asyncio.gather(*tasks.values(), return_exceptions=True)
    return finish('地点查询超时，部分地点无法确定' if timed_out else None)
