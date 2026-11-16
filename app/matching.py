"""Phase 1 golden meeting matching: facts determine fulfillment, names do not."""

from datetime import date

CITY_ALIASES = {'广州南': '广州', '北京西': '北京'}
AIRPORT_CITIES = {'广州白云国际机场': '广州', '广州白云机场': '广州', 'CAN': '广州',
                  '北京首都国际机场': '北京', '北京首都机场': '北京', 'PEK': '北京',
                  '北京大兴国际机场': '北京', '北京大兴机场': '北京', 'PKX': '北京'}


def match_materials(trip, requirements, materials):
    matches = []
    details = []
    for material in materials:
        if material['material_type'] != 'lodging_detail':
            continue
        f = material['fields']
        if (f.get('guest_name') == trip['traveler_name'] and f.get('hotel_name')
                and f.get('hotel_city') == trip['destination_city']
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
                mode = trip['outbound_mode'] if key == 'outbound_transport' else trip['return_mode']
                if kind != ('flight_document' if mode == 'flight' else 'rail_ticket'):
                    continue
                if kind == 'flight_document':
                    origin = AIRPORT_CITIES.get(f.get('origin_location'))
                    dest = AIRPORT_CITIES.get(f.get('destination_location'))
                else:
                    origin = CITY_ALIASES.get(f.get('origin_station'), f.get('origin_station'))
                    dest = CITY_ALIASES.get(f.get('destination_station'), f.get('destination_station'))
                route = (trip['origin_city'], trip['destination_city'])
                if key == 'return_transport':
                    route = route[::-1]
                candidate = (origin, dest) == route or not origin or not dest
                origin_field, dest_field = (('origin_location', 'destination_location') if kind == 'flight_document'
                                            else ('origin_station', 'destination_station'))
                fields_ok = (bool(f.get(origin_field)) and bool(f.get(dest_field))
                             and f.get('passenger_name') == trip['traveler_name'] and bool(f.get('travel_date'))
                             and trip['start_date'] <= f['travel_date'] <= trip['end_date'])
                confirmed = fields_ok and (origin, dest) == route
            elif key in ('conference_notice', 'training_notice') and kind == key:
                candidate = True
                confirmed = (f.get('activity_title') == trip['activity_title'] and f.get('activity_city') == trip['destination_city']
                             and bool(f.get('activity_start')) and bool(f.get('activity_end'))
                             and trip['start_date'] <= f['activity_start'] <= f['activity_end'] <= trip['end_date'])
                fields_ok = (bool(f.get('activity_title')) and f.get('activity_city') == trip['destination_city']
                             and bool(f.get('activity_start')) and bool(f.get('activity_end'))
                             and trip['start_date'] <= f['activity_start'] <= f['activity_end'] <= trip['end_date'])
            elif key == 'lodging_detail' and kind == 'lodging_detail':
                candidate = True
                confirmed = material in details
                fields_ok = confirmed
            elif key == 'lodging_invoice' and kind == 'lodging_invoice':
                candidate = True
                confirmed = bool(f.get('merchant_name')) and any(f['merchant_name'] == d['fields']['hotel_name'] for d in details)
                fields_ok = bool(f.get('merchant_name')) and bool(details)
            elif key == 'local_transport' and kind == 'local_transport_invoice':
                service_date = f.get('service_date')
                try:
                    valid_date = date.fromisoformat(service_date).isoformat() == service_date
                except (TypeError, ValueError):
                    valid_date = False
                if valid_date and not trip['start_date'] <= service_date <= trip['end_date']:
                    continue
                candidate = True
                confirmed = valid_date and bool(f.get('merchant_name'))
                fields_ok = confirmed
            if candidate:
                assignment = material.get('assignment_confirmation') or {}
                confirmed = fields_ok and (confirmed or assignment.get('requirement_key') == key)
                matches.append({'requirement_key': key, 'document_id': material['document_id'],
                                'state': 'satisfied' if confirmed else 'pending_confirmation'})
    return matches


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
