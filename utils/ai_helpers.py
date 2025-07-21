import requests 

def get_geolocation(ip_address):
    try:
        response = requests.get(f"https://ipapi.co/{ip_address}/json/")
        if response.status_code == 200:
            data = response.json()
            return {
                "country": data.get("country_name"),
                "city": data.get("city")
            }
    except:
        pass
    return {"country": "Unknown", "city": "Unknown"}