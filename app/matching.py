"""Phase 1 golden meeting matching: facts determine fulfillment, names do not."""

from collections import defaultdict
from datetime import date

from app.route_check import compare_route, normalize_location_text
from app.schemas import EndpointResolution, RouteCheck


def same_city(left, right):
    """Compare city labels while retaining the original extracted values."""
    left = (left or '').strip().removesuffix('市')
    right = (right or '').strip().removesuffix('市')
    return bool(left and right) and left == right


def evaluate_materials(trip, requirements, materials):
    matches = []
    hints = defaultdict(list)
    direction_checks = {}

    def is_valid_date(value):
        try:
            return date.fromisoformat(value).isoformat() == value
        except (TypeError, ValueError):
            return False

    def hint_name(document_id, name):
        if name and name != trip['traveler_name']:
            hints[document_id].append(f"材料姓名：{name}；本次差旅出差人：{trip['traveler_name']}，请核对。")

    def hint_period(document_id, start, end, label):
        if is_valid_date(start) and is_valid_date(end) and not trip['start_date'] <= start <= end <= trip['end_date']:
            hints[document_id].append(f"材料{label}期间：{start}至{end}；差旅期间：{trip['start_date']}至{trip['end_date']}，请核对。")

    details = []
    for material in materials:
        if material['material_type'] != 'lodging_detail':
            continue
        f = material['fields']
        if (f.get('guest_name') == trip['traveler_name'] and f.get('hotel_name')
                and same_city(f.get('hotel_city'), trip['destination_city'])
                and f.get('stay_start') and f.get('stay_end')
                and trip['start_date'] <= f['stay_start'] < f['stay_end'] <= trip['end_date']):
            details.append(material)
    for req in requirements:
        key = req['key']
        for material in materials:
            f, kind = material['fields'], material['material_type']
            candidate = False
            confirmed = False
            fields_ok = False
            if key in ('outbound_transport', 'return_transport') and kind in ('rail_ticket', 'flight_document'):
                document_id = material['document_id']
                hint_name(document_id, f.get('passenger_name'))
                travel_date = f.get('travel_date')
                if is_valid_date(travel_date) and not trip['start_date'] <= travel_date <= trip['end_date']:
                    hints[document_id].append(f"材料日期：{travel_date}；差旅期间：{trip['start_date']}至{trip['end_date']}，请核对。")
                mode = trip['outbound_mode'] if key == 'outbound_transport' else trip['return_mode']
                if kind != ('flight_document' if mode == 'flight' else 'rail_ticket'):
                    continue
                transport_type = 'flight' if kind == 'flight_document' else 'rail'
                origin_field, dest_field = (('origin_location', 'destination_location') if transport_type == 'flight'
                                            else ('origin_station', 'destination_station'))
                origin_text, dest_text = f.get(origin_field), f.get(dest_field)
                stored = material.get('route_check')
                stored = RouteCheck.model_validate(stored) if stored is not None else None
                if stored is not None and stored.transport_type == transport_type:
                    origin_evidence, dest_evidence = stored.origin, stored.destination
                else:
                    origin_evidence = EndpointResolution(text=origin_text, state='unknown', city=None, poi_id=None)
                    dest_evidence = EndpointResolution(text=dest_text, state='unknown', city=None, poi_id=None)
                check = compare_route(trip, transport_type, origin_evidence, dest_evidence,
                                      expected_origin_text=origin_text, expected_destination_text=dest_text)
                if check.status == 'unknown':
                    reason = check.reason
                    if (stored is not None and stored.transport_type == transport_type
                            and stored.status == 'unknown'
                            and (stored.origin.state == 'unknown' or stored.destination.state == 'unknown')
                            and normalize_location_text(stored.origin.text) == normalize_location_text(origin_text)
                            and normalize_location_text(stored.destination.text) == normalize_location_text(dest_text)):
                        reason = stored.reason or reason
                    hints[document_id].append(reason)
                else:
                    actual_route = tuple(normalize_location_text(c).removesuffix('市')
                                         for c in (check.origin.city, check.destination.city))
                    route = (trip['origin_city'], trip['destination_city'])
                    if key == 'return_transport':
                        route = route[::-1]
                    route = tuple(normalize_location_text(c).removesuffix('市') for c in route)
                    direction_checks.setdefault(document_id, (actual_route, []))[1].append(route)
                candidate = (check.status == 'unknown' or
                             (check.status == 'matched' and check.direction == ('outbound' if key == 'outbound_transport' else 'return')))
                fields_ok = (bool(normalize_location_text(origin_text)) and bool(normalize_location_text(dest_text))
                             and f.get('passenger_name') == trip['traveler_name'] and is_valid_date(travel_date)
                             and trip['start_date'] <= travel_date <= trip['end_date'])
                confirmed = fields_ok and check.status == 'matched' and candidate
            elif key in ('conference_notice', 'training_notice') and kind == key:
                candidate = True
                confirmed = (bool(f.get('activity_title')) and same_city(f.get('activity_city'), trip['destination_city'])
                             and bool(f.get('activity_start')) and bool(f.get('activity_end'))
                             and trip['start_date'] <= f['activity_start'] <= f['activity_end'] <= trip['end_date'])
                fields_ok = (bool(f.get('activity_title')) and same_city(f.get('activity_city'), trip['destination_city'])
                             and bool(f.get('activity_start')) and bool(f.get('activity_end'))
                             and trip['start_date'] <= f['activity_start'] <= f['activity_end'] <= trip['end_date'])
            elif key == 'lodging_detail' and kind == 'lodging_detail':
                candidate = True
                confirmed = material in details
                fields_ok = confirmed
            elif key == 'lodging_invoice' and kind == 'lodging_invoice':
                candidate = True
                confirmed = (bool(f.get('merchant_name')) and f.get('guest_name') == trip['traveler_name']
                             and same_city(f.get('hotel_city'), trip['destination_city'])
                             and bool(f.get('stay_start')) and bool(f.get('stay_end'))
                             and trip['start_date'] <= f['stay_start'] < f['stay_end'] <= trip['end_date'])
                fields_ok = confirmed
            elif key == 'local_transport' and kind == 'local_transport_invoice':
                service_date = f.get('service_date')
                try:
                    valid_date = date.fromisoformat(service_date).isoformat() == service_date
                except (TypeError, ValueError):
                    valid_date = False
                if valid_date and not trip['start_date'] <= service_date <= trip['end_date']:
                    hints[material['document_id']].append(f"材料日期：{service_date}；差旅期间：{trip['start_date']}至{trip['end_date']}，请核对。")
                    continue
                candidate = True
                confirmed = valid_date and bool(f.get('merchant_name'))
                fields_ok = confirmed
            document_id = material['document_id']
            if key in ('conference_notice', 'training_notice') and kind == key:
                city = f.get('activity_city')
                if city and not same_city(city, trip['destination_city']):
                    hints[document_id].append(f"材料城市：{city}；本次目的城市：{trip['destination_city']}，请核对。")
                hint_period(document_id, f.get('activity_start'), f.get('activity_end'), '活动')
                title = f.get('activity_title')
                if title and title != trip['activity_title']:
                    hints[document_id].append(f"通知活动名称：{title}；表单活动名称：{trip['activity_title']}，请核对（不影响齐套）。")
            elif key == kind and kind in ('lodging_invoice', 'lodging_detail'):
                hint_name(document_id, f.get('guest_name'))
                city = f.get('hotel_city')
                if city and not same_city(city, trip['destination_city']):
                    hints[document_id].append(f"材料城市：{city}；本次目的城市：{trip['destination_city']}，请核对。")
                hint_period(document_id, f.get('stay_start'), f.get('stay_end'), '住宿')
            if candidate:
                assignment = material.get('assignment_confirmation') or {}
                confirmed = fields_ok and (confirmed or assignment.get('requirement_key') == key)
                matches.append({'requirement_key': key, 'document_id': material['document_id'],
                                'state': 'satisfied' if confirmed else 'pending_confirmation'})
    for document_id, (actual_route, routes) in direction_checks.items():
        if actual_route not in routes:
            expected = '或'.join('→'.join(route) for route in routes)
            hints[document_id].append(f'材料行程：{"→".join(actual_route)}；本次对应行程为{expected}，请核对。')
    return matches, {document_id: list(dict.fromkeys(items)) for document_id, items in hints.items()}


def match_materials(trip, requirements, materials):
    """Compatibility for existing list-only test callers; evaluation has one implementation."""
    return evaluate_materials(trip, requirements, materials)[0]


def check_completeness(requirements, matches):
    missing, pending, satisfied = [], [], []
    for req in requirements:
        if not req['required']:
            req['status'] = 'optional'
            continue
        states = [m['state'] for m in matches if m['requirement_key'] == req['key']]
        if 'satisfied' in states:
            req['status'] = 'satisfied'
            satisfied.append(req['key'])
        elif states:
            req['status'] = 'pending_confirmation'
            pending.append(req['key'])
        else:
            req['status'] = 'missing'
            missing.append(req['key'])
    return dict(required_total=len(satisfied) + len(missing) + len(pending), satisfied_total=len(satisfied),
                missing_keys=missing, pending_keys=pending, warnings=[], can_package=not missing and not pending)
