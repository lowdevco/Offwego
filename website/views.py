import json
from datetime import date, datetime

from django.shortcuts import redirect, render

from .services.ai_planner import KERALA_DISTRICT_DATA, generate_kerala_trips


def index(request):
    return render(request, 'index.html')


def explore(request):
    return render(request, 'explore.html')


def about(request):
    return render(request, 'about.html')


def planner(request):
    context = {
        'districts': list(KERALA_DISTRICT_DATA.keys()),
        'district_data_json': json.dumps(KERALA_DISTRICT_DATA),
    }
    return render(request, 'planner.html', context)


def _render_results(request, params: dict, plan_data: dict):
    request.session['last_trip_plan'] = {
        'params': params,
        'plan': plan_data,
    }
    context = {
        'params': params,
        'plan': plan_data,
        'trips_json': json.dumps(plan_data['trips']),
        'dest_coords_json': json.dumps(plan_data['dest_coords']),
    }
    return render(request, 'results.html', context)


def results(request):
    if request.method == 'POST':
        dest_district = request.POST.get('destination_district', 'Ernakulam').strip()
        if dest_district not in KERALA_DISTRICT_DATA:
            dest_district = 'Ernakulam'

        from_date_str = request.POST.get('from_date', '').strip()
        to_date_str = request.POST.get('to_date', '').strip()
        try:
            from_dt = datetime.strptime(from_date_str, '%Y-%m-%d').date()
            to_dt = datetime.strptime(to_date_str, '%Y-%m-%d').date()
            if to_dt < from_dt:
                to_dt = from_dt
        except ValueError:
            from_dt = date.today()
            to_dt = from_dt

        num_days = max(1, (to_dt - from_dt).days + 1)

        try:
            people_count = max(1, int(request.POST.get('people_count', 2)))
        except (TypeError, ValueError):
            people_count = 2

        budget_mode = request.POST.get('budget_mode', 'custom').strip()
        try:
            budget_per_person = max(200, int(request.POST.get('budget_per_person', 2500)))
        except (TypeError, ValueError):
            budget_per_person = 1500 if budget_mode == 'budget' else 2500

        if budget_mode == 'budget':
            budget_per_person = min(budget_per_person, 1500 * num_days)

        raw_interests = request.POST.get('interests', '')
        interests = [item.strip() for item in raw_interests.split(',') if item.strip()]
        custom_mood = request.POST.get('custom_mood', '').strip()

        params = {
            'destination_district': dest_district,
            'from_date': from_dt.isoformat(),
            'to_date': to_dt.isoformat(),
            'num_days': num_days,
            'people_count': people_count,
            'budget_mode': budget_mode,
            'budget_per_person': budget_per_person,
            'interests': interests,
            'custom_mood': custom_mood,
        }

        plan_data = generate_kerala_trips(params)
        return _render_results(request, params, plan_data)

    payload = request.session.get('last_trip_plan')
    if not payload:
        return redirect('planner')

    return _render_results(request, payload['params'], payload['plan'])


def trip_detail(request, trip_index: int):
    payload = request.session.get('last_trip_plan')
    if not payload:
        return redirect('planner')

    trips = payload['plan'].get('trips', [])
    if trip_index < 0 or trip_index >= len(trips):
        return redirect('results')

    trip = trips[trip_index]
    params = payload['params']
    context = {
        'params': params,
        'plan': payload['plan'],
        'trip': trip,
        'trip_index': trip_index,
        'trip_json': json.dumps(trip),
        'dest_coords_json': json.dumps(payload['plan']['dest_coords']),
    }
    return render(request, 'trip_detail.html', context)
