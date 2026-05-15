import httpx
from fastapi import APIRouter, HTTPException, Query

router = APIRouter(prefix="/climat", tags=["climat"])

OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

WMO_ICONS = {
    0: ("☀️", "Dégagé"), 1: ("🌤️", "Partiellement nuageux"),
    2: ("⛅", "Variable"), 3: ("☁️", "Nuageux"),
    45: ("🌫️", "Brumeux"), 48: ("🌫️", "Brouillard"),
    51: ("🌦️", "Bruine légère"), 53: ("🌦️", "Bruine"), 55: ("🌧️", "Bruine forte"),
    61: ("🌧️", "Pluie faible"), 63: ("🌧️", "Pluie"), 65: ("🌧️", "Pluie forte"),
    71: ("🌨️", "Neige faible"), 73: ("🌨️", "Neige"), 75: ("❄️", "Neige forte"),
    80: ("🌦️", "Averses"), 81: ("🌦️", "Averses"), 82: ("⛈️", "Averses orageuses"),
    95: ("⛈️", "Orage"), 96: ("⛈️", "Orage + grêle"), 99: ("⛈️", "Orage violent"),
}


@router.get("/actuel")
def get_climat_actuel(
    lat: float = Query(..., description="Latitude"),
    lon: float = Query(..., description="Longitude"),
):
    params = {
        "latitude": lat, "longitude": lon,
        "current": ["temperature_2m", "relative_humidity_2m", "apparent_temperature",
                     "wind_speed_10m", "wind_direction_10m", "surface_pressure",
                     "precipitation", "weathercode", "cloud_cover"],
        "wind_speed_unit": "kmh", "timezone": "Africa/Algiers",
    }
    with httpx.Client(timeout=8) as client:
        resp = client.get(OPEN_METEO_URL, params=params)
    if resp.status_code != 200:
        raise HTTPException(502, "Erreur service météo")

    data = resp.json().get("current", {})
    wcode = data.get("weathercode", 0)
    icon, desc = WMO_ICONS.get(wcode, ("🌡️", "Inconnu"))

    return {
        "latitude": lat, "longitude": lon,
        "temperature": data.get("temperature_2m"),
        "apparent_temperature": data.get("apparent_temperature"),
        "humidity": data.get("relative_humidity_2m"),
        "wind_speed": data.get("wind_speed_10m"),
        "wind_direction": data.get("wind_direction_10m"),
        "pressure": data.get("surface_pressure"),
        "precipitation": data.get("precipitation"),
        "cloud_cover": data.get("cloud_cover"),
        "weathercode": wcode, "icon": icon, "description": desc,
        "time": data.get("time"),
    }


@router.get("/previsions")
def get_previsions(
    lat: float = Query(...), lon: float = Query(...),
    jours: int = Query(7, ge=1, le=16),
):
    params = {
        "latitude": lat, "longitude": lon,
        "daily": ["temperature_2m_max", "temperature_2m_min", "precipitation_sum",
                   "weathercode", "windspeed_10m_max"],
        "forecast_days": jours, "wind_speed_unit": "kmh", "timezone": "Africa/Algiers",
    }
    with httpx.Client(timeout=8) as client:
        resp = client.get(OPEN_METEO_URL, params=params)
    if resp.status_code != 200:
        raise HTTPException(502, "Erreur service prévisions")

    daily = resp.json().get("daily", {})
    dates = daily.get("time", [])
    result = []
    for i, date in enumerate(dates):
        wcode = daily["weathercode"][i]
        icon, desc = WMO_ICONS.get(wcode, ("🌡️", "Inconnu"))
        result.append({
            "date": date,
            "temp_max": daily["temperature_2m_max"][i],
            "temp_min": daily["temperature_2m_min"][i],
            "precipitation": daily["precipitation_sum"][i],
            "wind_max": daily["windspeed_10m_max"][i],
            "icon": icon, "description": desc,
        })
    return {"latitude": lat, "longitude": lon, "previsions": result}


@router.get("/historique")
def get_historique(
    lat: float = Query(...), lon: float = Query(...),
    date_debut: str = Query(..., description="YYYY-MM-DD"),
    date_fin: str = Query(..., description="YYYY-MM-DD"),
):
    params = {
        "latitude": lat, "longitude": lon,
        "start_date": date_debut, "end_date": date_fin,
        "daily": ["temperature_2m_max", "temperature_2m_min", "precipitation_sum",
                   "windspeed_10m_max"],
        "wind_speed_unit": "kmh", "timezone": "Africa/Algiers",
    }
    with httpx.Client(timeout=15) as client:
        resp = client.get("https://archive-api.open-meteo.com/v1/archive", params=params)
    if resp.status_code != 200:
        raise HTTPException(502, "Erreur données climatiques historiques")

    daily = resp.json().get("daily", {})
    dates = daily.get("time", [])
    result = [{
        "date": dates[i],
        "temp_max": daily["temperature_2m_max"][i],
        "temp_min": daily["temperature_2m_min"][i],
        "precipitation": daily["precipitation_sum"][i],
        "wind_max": daily["windspeed_10m_max"][i],
    } for i in range(len(dates))]
    return {"latitude": lat, "longitude": lon, "historique": result}
