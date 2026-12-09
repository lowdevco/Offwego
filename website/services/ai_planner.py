from concurrent.futures import ThreadPoolExecutor
import json
import logging
import math
import re
from typing import Any

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

# Coordinates and sample spots for all 14 Kerala districts (used for Step 1 map selection).
KERALA_DISTRICT_DATA: dict[str, dict[str, Any]] = {
    "Thiruvananthapuram": {
        "coords": (8.5241, 76.9366),
        "spots": [
            {"name": "Kovalam Beach", "lat": 8.4004, "lng": 76.9787, "vibe": "Beaches", "entry": 0, "desc": "Crescent-shaped coastline with lighthouse views and calm swimming bays."},
            {"name": "Ponmudi Hills", "lat": 8.7599, "lng": 77.1169, "vibe": "Hill Stations", "entry": 40, "desc": "Misty hairpin bends, tea estates, and cool mountain trails."},
            {"name": "Padmanabhaswamy Temple & Fort", "lat": 8.4830, "lng": 76.9436, "vibe": "Heritage & Culture", "entry": 0, "desc": "Historic Dravidian architecture and old Travancore heritage streets."},
            {"name": "Poovar Backwaters", "lat": 8.3168, "lng": 77.0717, "vibe": "Backwaters", "entry": 400, "desc": "Golden sandbank where river, backwaters, and sea meet."},
        ],
    },
    "Kollam": {
        "coords": (8.8932, 76.6141),
        "spots": [
            {"name": "Munroe Island", "lat": 8.9945, "lng": 76.6116, "vibe": "Backwaters", "entry": 350, "desc": "Quiet mangrove canals ideal for sunrise canoeing."},
            {"name": "Jatayu Earth's Center", "lat": 8.8660, "lng": 76.8672, "vibe": "Adventure & Treks", "entry": 450, "desc": "Hilltop sculpture park with cable car and panoramic views."},
            {"name": "Palaruvi Waterfalls", "lat": 8.9439, "lng": 77.1636, "vibe": "Wildlife & Forests", "entry": 50, "desc": "Forest-fringed cascade near Aryankavu."},
            {"name": "Thangassery Lighthouse", "lat": 8.8806, "lng": 76.5660, "vibe": "Beaches", "entry": 20, "desc": "Colonial-era coastal lighthouse overlooking the Arabian Sea."},
        ],
    },
    "Pathanamthitta": {
        "coords": (9.2648, 76.7870),
        "spots": [
            {"name": "Gavi Eco-Tourism", "lat": 9.4366, "lng": 77.1656, "vibe": "Wildlife & Forests", "entry": 350, "desc": "Lush evergreen forest reserve with misty lakes and wildlife."},
            {"name": "Konni Elephant Reserve", "lat": 9.2286, "lng": 76.8469, "vibe": "Wildlife & Forests", "entry": 30, "desc": "Historic elephant training center and bamboo-rafting river."},
            {"name": "Aranmula Heritage Village", "lat": 9.3275, "lng": 76.6881, "vibe": "Heritage & Culture", "entry": 0, "desc": "Famous for metal mirrors (Aranmula Kannadi) and snake boat culture."},
        ],
    },
    "Alappuzha": {
        "coords": (9.4981, 76.3388),
        "spots": [
            {"name": "Alleppey Backwaters & Shikara", "lat": 9.4900, "lng": 76.3600, "vibe": "Backwaters", "entry": 500, "desc": "Iconic palm-lined canals, paddy fields, and houseboat cruises."},
            {"name": "Marari Beach", "lat": 9.6009, "lng": 76.2981, "vibe": "Beaches", "entry": 0, "desc": "Peaceful fishing village coastline perfect for sunsets."},
            {"name": "Kuttanad Paddy Fields", "lat": 9.4200, "lng": 76.4300, "vibe": "Cafes & Food", "entry": 0, "desc": "Below-sea-level farming region with toddy-shop seafood."},
        ],
    },
    "Kottayam": {
        "coords": (9.5916, 76.5222),
        "spots": [
            {"name": "Kumarakom Bird Sanctuary", "lat": 9.6274, "lng": 76.4288, "vibe": "Backwaters", "entry": 100, "desc": "Vembanad lakeside mangroves and migratory bird trails."},
            {"name": "Illickal Kallu", "lat": 9.7544, "lng": 76.8211, "vibe": "Adventure & Treks", "entry": 30, "desc": "Dramatic hilltop monolith with sweeping Western Ghats views."},
            {"name": "Illaveezhapoonchira", "lat": 9.7764, "lng": 76.7836, "vibe": "Hill Stations", "entry": 20, "desc": "Windy alpine-like valley surrounded by three hillocks."},
        ],
    },
    "Idukki": {
        "coords": (9.9189, 77.1025),
        "spots": [
            {"name": "Munnar Tea Gardens", "lat": 10.0889, "lng": 77.0595, "vibe": "Hill Stations", "entry": 150, "desc": "Rolling emerald tea plantations and Eravikulam viewpoints."},
            {"name": "Vagamon Pine Forests", "lat": 9.6862, "lng": 76.9052, "vibe": "Hill Stations", "entry": 50, "desc": "Cool meadows, pine valleys, and paragliding ridges."},
            {"name": "Thekkady & Periyar Lake", "lat": 9.6031, "lng": 77.1615, "vibe": "Wildlife & Forests", "entry": 450, "desc": "Boat safari on Periyar Lake surrounded by spice hills."},
            {"name": "Idukki Arch Dam", "lat": 9.8435, "lng": 76.9762, "vibe": "Heritage & Culture", "entry": 40, "desc": "Engineering marvel nestled between Kuravan and Kurathi hills."},
        ],
    },
    "Ernakulam": {
        "coords": (9.9816, 76.2999),
        "spots": [
            {"name": "Fort Kochi & Chinese Nets", "lat": 9.9658, "lng": 76.2421, "vibe": "Heritage & Culture", "entry": 0, "desc": "Art cafes, colonial lanes, spice markets, and sunset fishing nets."},
            {"name": "Cherai Beach", "lat": 10.1416, "lng": 76.1783, "vibe": "Beaches", "entry": 0, "desc": "Golden shoreline bordered by backwaters on Vypeen Island."},
            {"name": "Thattekad Bird Sanctuary", "lat": 10.1306, "lng": 76.6853, "vibe": "Wildlife & Forests", "entry": 100, "desc": "Salim Ali bird sanctuary along the Periyar river."},
            {"name": "Marine Drive & Jew Town", "lat": 9.9574, "lng": 76.2597, "vibe": "Cafes & Food", "entry": 0, "desc": "Waterfront promenade, antique shops, and Kochi street food."},
        ],
    },
    "Thrissur": {
        "coords": (10.5276, 76.2144),
        "spots": [
            {"name": "Athirappilly Waterfalls", "lat": 10.2851, "lng": 76.5698, "vibe": "Wildlife & Forests", "entry": 50, "desc": "Kerala's largest waterfall roaring through Sholayar forest."},
            {"name": "Vadakkunnathan Temple & Round", "lat": 10.5244, "lng": 76.2143, "vibe": "Heritage & Culture", "entry": 0, "desc": "Ancient wooden-roofed temple at the heart of Thrissur."},
            {"name": "Snehatheeram Beach", "lat": 10.4355, "lng": 76.0850, "vibe": "Beaches", "entry": 20, "desc": "Clean family beach with landscaped garden promenade."},
        ],
    },
    "Palakkad": {
        "coords": (10.7867, 76.6548),
        "spots": [
            {"name": "Nelliyampathy Hills", "lat": 10.5356, "lng": 76.6936, "vibe": "Hill Stations", "entry": 50, "desc": "Orange orchards, coffee estates, and Seetharkundu cliff."},
            {"name": "Palakkad Fort", "lat": 10.7640, "lng": 76.6572, "vibe": "Heritage & Culture", "entry": 25, "desc": "Well-preserved 18th-century granite fort with moat."},
            {"name": "Silent Valley Buffer Zone", "lat": 11.0642, "lng": 76.4452, "vibe": "Wildlife & Forests", "entry": 200, "desc": "Pristine rainforest biodiversity hotspot."},
        ],
    },
    "Malappuram": {
        "coords": (11.0510, 76.0711),
        "spots": [
            {"name": "Nilambur Teak Museum & Conolly's Plot", "lat": 11.2775, "lng": 76.2255, "vibe": "Wildlife & Forests", "entry": 60, "desc": "World's oldest teak plantation and hanging bridge."},
            {"name": "Mini Ooty (Arimbra Hills)", "lat": 11.1636, "lng": 75.9517, "vibe": "Hill Stations", "entry": 30, "desc": "Breezy hilltop viewpoint popular for morning mist."},
            {"name": "Kottakkunnu Park", "lat": 11.0441, "lng": 76.0749, "vibe": "Heritage & Culture", "entry": 20, "desc": "Hilltop garden with fort ruins and sunset views."},
        ],
    },
    "Kozhikode": {
        "coords": (11.2588, 75.7804),
        "spots": [
            {"name": "Kappad Beach", "lat": 11.3879, "lng": 75.7183, "vibe": "Beaches", "entry": 0, "desc": "Historic rocky shoreline with calm waves and coastal walk."},
            {"name": "Kozhikode Beach & SM Street", "lat": 11.2535, "lng": 75.7745, "vibe": "Cafes & Food", "entry": 0, "desc": "Famous Malabar biryani, halwa, and breezy pier sunsets."},
            {"name": "Thusharagiri Waterfalls", "lat": 11.4728, "lng": 76.0543, "vibe": "Adventure & Treks", "entry": 40, "desc": "Three-tier forest waterfall at the foothills of Wayanad."},
        ],
    },
    "Wayanad": {
        "coords": (11.6854, 76.1320),
        "spots": [
            {"name": "Edakkal Caves", "lat": 11.6267, "lng": 76.2355, "vibe": "Heritage & Culture", "entry": 60, "desc": "Prehistoric rock carvings perched atop Ambukuthi Mala."},
            {"name": "Chembra Peak", "lat": 11.5472, "lng": 76.0825, "vibe": "Adventure & Treks", "entry": 150, "desc": "Scenic mountain trek passing a natural heart-shaped lake."},
            {"name": "Banasura Sagar Dam", "lat": 11.6708, "lng": 75.9574, "vibe": "Hill Stations", "entry": 40, "desc": "India's largest earthen dam framed by misty peaks."},
            {"name": "Kuruva Island", "lat": 11.8217, "lng": 76.0921, "vibe": "Wildlife & Forests", "entry": 110, "desc": "Protected river delta islands reached by bamboo raft."},
        ],
    },
    "Kannur": {
        "coords": (11.8745, 75.3704),
        "spots": [
            {"name": "Muzhappilangad Drive-in Beach", "lat": 11.7924, "lng": 75.4443, "vibe": "Beaches", "entry": 50, "desc": "Asia's longest drive-in beach stretching over 4 km."},
            {"name": "St. Angelo Fort", "lat": 11.8542, "lng": 75.3716, "vibe": "Heritage & Culture", "entry": 25, "desc": "16th-century sea-facing laterite fort built by the Portuguese."},
            {"name": "Paithalmala", "lat": 12.1670, "lng": 75.5653, "vibe": "Adventure & Treks", "entry": 50, "desc": "Grassland hill trek along the Kerala-Karnataka border."},
        ],
    },
    "Kasaragod": {
        "coords": (12.4996, 74.9869),
        "spots": [
            {"name": "Bekal Fort & Beach", "lat": 12.3924, "lng": 75.0332, "vibe": "Heritage & Culture", "entry": 25, "desc": "Iconic keyhole-shaped coastal fort overlooking Bekal Bay."},
            {"name": "Ranipuram Hills", "lat": 12.4199, "lng": 75.3519, "vibe": "Hill Stations", "entry": 50, "desc": "Shola forests and misty trekking ridges."},
            {"name": "Valiyaparamba Backwaters", "lat": 12.1489, "lng": 75.1344, "vibe": "Backwaters", "entry": 300, "desc": "Serene northern backwater stretch fed by four rivers."},
        ],
    },
}

_GEOCODE_CACHE: dict[str, tuple[float, float] | None] = {}
_KERALA_BOUNDS = (8.1, 12.9, 74.8, 77.6)  # min_lat, max_lat, min_lng, max_lng


def _near_district(lat: float, lng: float, district: str) -> bool:
    if not (
        _KERALA_BOUNDS[0] <= lat <= _KERALA_BOUNDS[1]
        and _KERALA_BOUNDS[2] <= lng <= _KERALA_BOUNDS[3]
    ):
        return False
    center = KERALA_DISTRICT_DATA.get(district, {}).get("coords")
    if not center:
        return True
    return haversine_km(lat, lng, center[0], center[1]) <= 85.0


def _geocode_place(name: str, district: str) -> tuple[float, float] | None:
    """Resolve a Kerala landmark name to real OSM coordinates via Photon, then Nominatim."""
    cache_key = f"{name.lower()}|{district.lower()}"
    if cache_key in _GEOCODE_CACHE:
        return _GEOCODE_CACHE[cache_key]

    queries = [f"{name}, {district}, Kerala, India", f"{name}, Kerala, India"]
    headers = {"User-Agent": "OffwegoKeralaPlanner/1.0"}

    for q in queries:
        try:
            resp = requests.get(
                "https://photon.komoot.io/api/",
                params={"q": q, "limit": 3},
                headers=headers,
                timeout=6,
            )
            if resp.ok:
                for feat in resp.json().get("features", []):
                    coords = feat.get("geometry", {}).get("coordinates", [])
                    if len(coords) == 2:
                        lng, lat = float(coords[0]), float(coords[1])
                        if _near_district(lat, lng, district):
                            _GEOCODE_CACHE[cache_key] = (lat, lng)
                            return (lat, lng)
        except Exception:
            pass

    # Fallback to Nominatim for the primary query
    try:
        resp = requests.get(
            "https://nominatim.openstreetmap.org/search",
            params={"q": queries[0], "format": "json", "limit": 1},
            headers=headers,
            timeout=6,
        )
        if resp.ok and resp.json():
            item = resp.json()[0]
            lat, lng = float(item["lat"]), float(item["lon"])
            if _near_district(lat, lng, district):
                _GEOCODE_CACHE[cache_key] = (lat, lng)
                return (lat, lng)
    except Exception:
        pass

    _GEOCODE_CACHE[cache_key] = None
    return None


def _geocode_trips_stops(trips: list[dict[str, Any]], district: str) -> None:
    """Replace AI-guessed coordinates with verified OpenStreetMap coordinates in parallel."""
    tasks: list[tuple[dict[str, Any], str]] = []
    for trip in trips:
        for stop in trip.get("stops", []):
            query_name = stop.get("geocode_query") or stop.get("name", "")
            if query_name:
                tasks.append((stop, query_name))

    if not tasks:
        return

    with ThreadPoolExecutor(max_workers=6) as pool:
        futures = [
            (stop, pool.submit(_geocode_place, query_name, district))
            for stop, query_name in tasks
        ]
        for stop, future in futures:
            coords = future.result()
            if coords:
                stop["lat"], stop["lng"] = coords[0], coords[1]
                stop["geocoded"] = True
            else:
                # Clear unverified AI coordinates so map doesn't show bogus pins in water
                stop["lat"] = None
                stop["lng"] = None
                stop["geocoded"] = False


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Calculate great-circle distance in kilometers between two coordinates."""
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 1)


def _extract_json_object(raw_text: str) -> dict[str, Any]:
    """Parse JSON from model output, stripping markdown fences if present."""
    cleaned = raw_text.strip()
    fence_match = re.search(r"```(?:json)?\s*([\s\S]*?)```", cleaned)
    if fence_match:
        cleaned = fence_match.group(1).strip()
    return json.loads(cleaned)


def _build_prompt(params: dict[str, Any]) -> str:
    """Create a detailed prompt requesting timed itineraries, itemized budget, and real Kerala landmarks."""
    interests_list = list(params.get("interests") or [])
    custom_mood = (params.get("custom_mood") or "").strip()
    if custom_mood:
        interests_list.append(f"Custom mood: {custom_mood}")
    interests_str = ", ".join(interests_list) if interests_list else "General sightseeing"
    budget_text = (
        f"Budget-friendly / backpacker style (aim around ₹{params['budget_per_person']} per person)"
        if params["budget_mode"] == "budget"
        else f"Maximum ₹{params['budget_per_person']} per person"
    )

    return f"""You are an expert Kerala local trip planner. Create 3 distinct, realistic, fully actionable trip/outing options strictly within {params['destination_district']} district, Kerala.

Trip Parameters:
- Destination District: {params['destination_district']}, Kerala
- Dates: {params['from_date']} to {params['to_date']} ({params['num_days']} day(s))
- Travellers: {params['people_count']} person(s)
- Budget: {budget_text}
- Mood / Interests: {interests_str}

Return ONLY valid JSON matching this exact schema:
{{
  "trips": [
    {{
      "id": "opt-1",
      "title": "Short catchy title",
      "tagline": "One-sentence summary of the outing",
      "vibe": "Primary mood/category",
      "duration_label": "{params['num_days']} Day(s)",
      "best_base_area": "Best town/area to stay or base from in {params['destination_district']}",
      "recommended_transport": "Best way to get around (e.g. Rented scooter ~₹500/day or local auto/KSRTC)",
      "cost_per_person": 2000,
      "total_group_cost": {2000 * params['people_count']},
      "cost_breakdown": {{
        "transport": 400,
        "transport_note": "Auto/cab share or bus fares between stops",
        "stay": 0,
        "stay_note": "Budget homestay per night or ₹0 for 1-day outing",
        "food": 700,
        "food_note": "Breakfast, Sadya/local lunch, evening tea & dinner",
        "entry_and_activities": 600,
        "activities_note": "Entry tickets, boating, or park permits",
        "misc_buffer": 300,
        "misc_note": "Drinking water, parking, tips & emergency buffer"
      }},
      "packing_tips": ["Tip 1", "Tip 2", "Tip 3"],
      "food_to_try": ["Local dish or specialty 1", "Local dish or specialty 2"],
      "stops": [
        {{
          "name": "Exact real landmark name",
          "geocode_query": "Exact real landmark name",
          "category": "Beach / Waterfall / Fort / Backwaters / Viewpoint",
          "best_time": "e.g. 07:00 AM - 09:30 AM",
          "description": "1 concise sentence on what makes it special",
          "estimated_cost": 100
        }}
      ],
      "itinerary": [
        {{
          "day": 1,
          "title": "Day theme",
          "schedule": [
            {{
              "time": "07:30 AM – 09:30 AM",
              "activity": "Stop or meal name",
              "duration": "2 hrs",
              "travel_info": "Start of day / 20 min drive (~9 km)",
              "cost": 150,
              "details": "What to do, ticket timing, or local tip"
            }}
          ]
        }}
      ]
    }}
  ]
}}

Critical Rules:
- Every stop MUST be a REAL, famous, verifiable tourist landmark, beach, waterfall, fort, dam, sanctuary, or town in {params['destination_district']} (NEVER invent fictional café or viewpoint names).
- Keep `geocode_query` clean (just the official place name, e.g. "Thangassery Lighthouse" or "Munroe Island" or "Ashtamudi Lake").
- Include 3 to 4 stops per trip and {params['num_days']} itinerary day(s) per trip, with 4 timed schedule blocks per day (morning, lunch, afternoon, evening). Keep descriptions concise (under 18 words each).
- Ensure `cost_per_person` equals `transport + stay + food + entry_and_activities + misc_buffer` and fits the user's budget realistically in INR.
- Make the 3 options genuinely different in pace and focus."""


def _call_gemini(prompt: str) -> dict[str, Any]:
    api_key = getattr(settings, "GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured.")

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
    }
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.6,
        },
    }
    last_err = None
    for model_name in ("gemini-3-flash-preview", "gemini-3.1-flash-lite"):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent"
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=45)
            if not resp.ok:
                last_err = f"HTTP {resp.status_code} from Gemini ({model_name})"
                if resp.status_code in (401, 403):
                    break
                continue
            data = resp.json()
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            parsed = _extract_json_object(text)
            if isinstance(parsed.get("trips"), list) and parsed["trips"]:
                return parsed
            last_err = f"Gemini ({model_name}) returned empty trips list."
        except Exception as exc:
            last_err = str(exc)

    raise RuntimeError(last_err or "Gemini API failed.")


def _call_groq(prompt: str) -> dict[str, Any]:
    api_key = getattr(settings, "GROQ_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    last_err = None
    for model_name in ("openai/gpt-oss-120b", "openai/gpt-oss-20b"):
        payload = {
            "model": model_name,
            "messages": [
                {"role": "system", "content": "You are a Kerala travel expert. Always respond with valid JSON only."},
                {"role": "user", "content": prompt},
            ],
            "response_format": {"type": "json_object"},
            "max_completion_tokens": 8192,
            "reasoning_effort": "low",
            "temperature": 0.6,
        }
        try:
            resp = requests.post(url, headers=headers, json=payload, timeout=30)
            if not resp.ok:
                last_err = f"HTTP {resp.status_code} from Groq ({model_name})"
                if resp.status_code in (401, 403):
                    break
                continue
            data = resp.json()
            text = data["choices"][0]["message"]["content"]
            parsed = _extract_json_object(text)
            if isinstance(parsed.get("trips"), list) and parsed["trips"]:
                return parsed
            last_err = f"Groq ({model_name}) returned empty trips list."
        except Exception as exc:
            last_err = str(exc)

    raise RuntimeError(last_err or "Groq API failed.")


def generate_kerala_trips(params: dict[str, Any]) -> dict[str, Any]:
    """Generate trip options strictly from AI (Groq default, failover to Gemini) with real OSM geocoding."""
    dest = params["destination_district"]
    dest_coords = KERALA_DISTRICT_DATA.get(dest, KERALA_DISTRICT_DATA["Ernakulam"])["coords"]

    prompt = _build_prompt(params)
    primary = getattr(settings, "AI_PROVIDER", "groq").lower().strip()
    order = ["groq", "gemini"] if primary != "gemini" else ["gemini", "groq"]

    providers = {
        "gemini": _call_gemini,
        "groq": _call_groq,
    }

    errors: list[str] = []
    for provider_name in order:
        try:
            result = providers[provider_name](prompt)
            trips = result["trips"]
            _geocode_trips_stops(trips, dest)
            return {
                "provider": provider_name,
                "fallback_notice": (
                    f"Primary AI ({order[0].title()}) failed; seamlessly switched to {provider_name.title()}."
                    if provider_name != order[0]
                    else None
                ),
                "error": None,
                "errors": errors,
                "dest_coords": list(dest_coords),
                "trips": trips,
            }
        except Exception as exc:
            logger.warning("AI provider %s failed: %s", provider_name, exc)
            errors.append(f"{provider_name.title()}: {exc}")

    return {
        "provider": None,
        "fallback_notice": None,
        "error": "Could not generate AI trip options because both Groq and Gemini failed or have no API key configured.",
        "errors": errors,
        "dest_coords": list(dest_coords),
        "trips": [],
    }
