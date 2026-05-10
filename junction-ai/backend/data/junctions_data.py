"""
Multi-city junction data.
Each city has 4-6 monitored junctions with 4-direction approach coordinates
(~80m offset from junction centre, where TomTom flow snaps to road segment).
"""

CITIES = {
    "pune": {
        "name": "Pune",
        "center": {"lat": 18.5204, "lon": 73.8567},
        "zoom": 12,
        "junctions": [
            {"id": "pn1", "name": "University Chowk", "lat": 18.5536, "lon": 73.8261,
             "approaches": {"N": {"lat": 18.5544, "lon": 73.8262}, "S": {"lat": 18.5528, "lon": 73.8260},
                            "E": {"lat": 18.5536, "lon": 73.8270}, "W": {"lat": 18.5536, "lon": 73.8252}}},
            {"id": "pn2", "name": "Shivaji Nagar", "lat": 18.5314, "lon": 73.8446,
             "approaches": {"N": {"lat": 18.5322, "lon": 73.8447}, "S": {"lat": 18.5306, "lon": 73.8445},
                            "E": {"lat": 18.5314, "lon": 73.8455}, "W": {"lat": 18.5314, "lon": 73.8437}}},
            {"id": "pn3", "name": "Hinjewadi Phase 1", "lat": 18.5908, "lon": 73.7380,
             "approaches": {"N": {"lat": 18.5916, "lon": 73.7381}, "S": {"lat": 18.5900, "lon": 73.7379},
                            "E": {"lat": 18.5908, "lon": 73.7389}, "W": {"lat": 18.5908, "lon": 73.7371}}},
            {"id": "pn4", "name": "Koregaon Park", "lat": 18.5362, "lon": 73.8939,
             "approaches": {"N": {"lat": 18.5370, "lon": 73.8940}, "S": {"lat": 18.5354, "lon": 73.8938},
                            "E": {"lat": 18.5362, "lon": 73.8948}, "W": {"lat": 18.5362, "lon": 73.8930}}},
            {"id": "pn5", "name": "Swargate", "lat": 18.5018, "lon": 73.8587,
             "approaches": {"N": {"lat": 18.5026, "lon": 73.8588}, "S": {"lat": 18.5010, "lon": 73.8586},
                            "E": {"lat": 18.5018, "lon": 73.8596}, "W": {"lat": 18.5018, "lon": 73.8578}}},
            {"id": "pn6", "name": "Hadapsar Gadital", "lat": 18.5089, "lon": 73.9260,
             "approaches": {"N": {"lat": 18.5097, "lon": 73.9261}, "S": {"lat": 18.5081, "lon": 73.9259},
                            "E": {"lat": 18.5089, "lon": 73.9269}, "W": {"lat": 18.5089, "lon": 73.9251}}},
        ],
    },
    "mumbai": {
        "name": "Mumbai",
        "center": {"lat": 19.0760, "lon": 72.8777},
        "zoom": 11,
        "junctions": [
            {"id": "mb1", "name": "Bandra Junction", "lat": 19.0596, "lon": 72.8295,
             "approaches": {"N": {"lat": 19.0604, "lon": 72.8296}, "S": {"lat": 19.0588, "lon": 72.8294},
                            "E": {"lat": 19.0596, "lon": 72.8304}, "W": {"lat": 19.0596, "lon": 72.8286}}},
            {"id": "mb2", "name": "Andheri East", "lat": 19.1136, "lon": 72.8697,
             "approaches": {"N": {"lat": 19.1144, "lon": 72.8698}, "S": {"lat": 19.1128, "lon": 72.8696},
                            "E": {"lat": 19.1136, "lon": 72.8706}, "W": {"lat": 19.1136, "lon": 72.8688}}},
            {"id": "mb3", "name": "Dadar TT", "lat": 19.0186, "lon": 72.8430,
             "approaches": {"N": {"lat": 19.0194, "lon": 72.8431}, "S": {"lat": 19.0178, "lon": 72.8429},
                            "E": {"lat": 19.0186, "lon": 72.8439}, "W": {"lat": 19.0186, "lon": 72.8421}}},
            {"id": "mb4", "name": "Worli Naka", "lat": 19.0176, "lon": 72.8170,
             "approaches": {"N": {"lat": 19.0184, "lon": 72.8171}, "S": {"lat": 19.0168, "lon": 72.8169},
                            "E": {"lat": 19.0176, "lon": 72.8179}, "W": {"lat": 19.0176, "lon": 72.8161}}},
            {"id": "mb5", "name": "Sion Circle", "lat": 19.0407, "lon": 72.8623,
             "approaches": {"N": {"lat": 19.0415, "lon": 72.8624}, "S": {"lat": 19.0399, "lon": 72.8622},
                            "E": {"lat": 19.0407, "lon": 72.8632}, "W": {"lat": 19.0407, "lon": 72.8614}}},
            {"id": "mb6", "name": "Kurla LBS", "lat": 19.0728, "lon": 72.8826,
             "approaches": {"N": {"lat": 19.0736, "lon": 72.8827}, "S": {"lat": 19.0720, "lon": 72.8825},
                            "E": {"lat": 19.0728, "lon": 72.8835}, "W": {"lat": 19.0728, "lon": 72.8817}}},
        ],
    },
    "bangalore": {
        "name": "Bangalore",
        "center": {"lat": 12.9716, "lon": 77.5946},
        "zoom": 12,
        "junctions": [
            {"id": "bl1", "name": "Silk Board", "lat": 12.9176, "lon": 77.6225,
             "approaches": {"N": {"lat": 12.9184, "lon": 77.6226}, "S": {"lat": 12.9168, "lon": 77.6224},
                            "E": {"lat": 12.9176, "lon": 77.6234}, "W": {"lat": 12.9176, "lon": 77.6216}}},
            {"id": "bl2", "name": "Hebbal Flyover", "lat": 13.0356, "lon": 77.5970,
             "approaches": {"N": {"lat": 13.0364, "lon": 77.5971}, "S": {"lat": 13.0348, "lon": 77.5969},
                            "E": {"lat": 13.0356, "lon": 77.5979}, "W": {"lat": 13.0356, "lon": 77.5961}}},
            {"id": "bl3", "name": "Marathahalli Bridge", "lat": 12.9591, "lon": 77.6974,
             "approaches": {"N": {"lat": 12.9599, "lon": 77.6975}, "S": {"lat": 12.9583, "lon": 77.6973},
                            "E": {"lat": 12.9591, "lon": 77.6983}, "W": {"lat": 12.9591, "lon": 77.6965}}},
            {"id": "bl4", "name": "Trinity Circle", "lat": 12.9719, "lon": 77.6189,
             "approaches": {"N": {"lat": 12.9727, "lon": 77.6190}, "S": {"lat": 12.9711, "lon": 77.6188},
                            "E": {"lat": 12.9719, "lon": 77.6198}, "W": {"lat": 12.9719, "lon": 77.6180}}},
            {"id": "bl5", "name": "Electronic City", "lat": 12.8456, "lon": 77.6603,
             "approaches": {"N": {"lat": 12.8464, "lon": 77.6604}, "S": {"lat": 12.8448, "lon": 77.6602},
                            "E": {"lat": 12.8456, "lon": 77.6612}, "W": {"lat": 12.8456, "lon": 77.6594}}},
            {"id": "bl6", "name": "KR Puram", "lat": 13.0072, "lon": 77.6962,
             "approaches": {"N": {"lat": 13.0080, "lon": 77.6963}, "S": {"lat": 13.0064, "lon": 77.6961},
                            "E": {"lat": 13.0072, "lon": 77.6971}, "W": {"lat": 13.0072, "lon": 77.6953}}},
        ],
    },
    "chennai": {
        "name": "Chennai",
        "center": {"lat": 13.0827, "lon": 80.2707},
        "zoom": 12,
        "junctions": [
            {"id": "ch1", "name": "Anna Nagar Roundtana", "lat": 13.0850, "lon": 80.2101,
             "approaches": {"N": {"lat": 13.0858, "lon": 80.2102}, "S": {"lat": 13.0842, "lon": 80.2100},
                            "E": {"lat": 13.0850, "lon": 80.2110}, "W": {"lat": 13.0850, "lon": 80.2092}}},
            {"id": "ch2", "name": "Kathipara Junction", "lat": 13.0080, "lon": 80.1995,
             "approaches": {"N": {"lat": 13.0088, "lon": 80.1996}, "S": {"lat": 13.0072, "lon": 80.1994},
                            "E": {"lat": 13.0080, "lon": 80.2004}, "W": {"lat": 13.0080, "lon": 80.1986}}},
            {"id": "ch3", "name": "T Nagar Pondy Bazaar", "lat": 13.0418, "lon": 80.2341,
             "approaches": {"N": {"lat": 13.0426, "lon": 80.2342}, "S": {"lat": 13.0410, "lon": 80.2340},
                            "E": {"lat": 13.0418, "lon": 80.2350}, "W": {"lat": 13.0418, "lon": 80.2332}}},
            {"id": "ch4", "name": "Tidel Park", "lat": 12.9907, "lon": 80.2462,
             "approaches": {"N": {"lat": 12.9915, "lon": 80.2463}, "S": {"lat": 12.9899, "lon": 80.2461},
                            "E": {"lat": 12.9907, "lon": 80.2471}, "W": {"lat": 12.9907, "lon": 80.2453}}},
            {"id": "ch5", "name": "Koyambedu", "lat": 13.0697, "lon": 80.1948,
             "approaches": {"N": {"lat": 13.0705, "lon": 80.1949}, "S": {"lat": 13.0689, "lon": 80.1947},
                            "E": {"lat": 13.0697, "lon": 80.1957}, "W": {"lat": 13.0697, "lon": 80.1939}}},
            {"id": "ch6", "name": "Adyar Signal", "lat": 13.0067, "lon": 80.2570,
             "approaches": {"N": {"lat": 13.0075, "lon": 80.2571}, "S": {"lat": 13.0059, "lon": 80.2569},
                            "E": {"lat": 13.0067, "lon": 80.2579}, "W": {"lat": 13.0067, "lon": 80.2561}}},
        ],
    },
    "delhi": {
        "name": "Delhi",
        "center": {"lat": 28.6139, "lon": 77.2090},
        "zoom": 11,
        "junctions": [
            {"id": "dl1", "name": "ITO Crossing", "lat": 28.6280, "lon": 77.2410,
             "approaches": {"N": {"lat": 28.6288, "lon": 77.2411}, "S": {"lat": 28.6272, "lon": 77.2409},
                            "E": {"lat": 28.6280, "lon": 77.2419}, "W": {"lat": 28.6280, "lon": 77.2401}}},
            {"id": "dl2", "name": "AIIMS Flyover", "lat": 28.5672, "lon": 77.2100,
             "approaches": {"N": {"lat": 28.5680, "lon": 77.2101}, "S": {"lat": 28.5664, "lon": 77.2099},
                            "E": {"lat": 28.5672, "lon": 77.2109}, "W": {"lat": 28.5672, "lon": 77.2091}}},
            {"id": "dl3", "name": "Dhaula Kuan", "lat": 28.5921, "lon": 77.1607,
             "approaches": {"N": {"lat": 28.5929, "lon": 77.1608}, "S": {"lat": 28.5913, "lon": 77.1606},
                            "E": {"lat": 28.5921, "lon": 77.1616}, "W": {"lat": 28.5921, "lon": 77.1598}}},
            {"id": "dl4", "name": "Connaught Place", "lat": 28.6315, "lon": 77.2167,
             "approaches": {"N": {"lat": 28.6323, "lon": 77.2168}, "S": {"lat": 28.6307, "lon": 77.2166},
                            "E": {"lat": 28.6315, "lon": 77.2176}, "W": {"lat": 28.6315, "lon": 77.2158}}},
            {"id": "dl5", "name": "Moolchand Flyover", "lat": 28.5660, "lon": 77.2376,
             "approaches": {"N": {"lat": 28.5668, "lon": 77.2377}, "S": {"lat": 28.5652, "lon": 77.2375},
                            "E": {"lat": 28.5660, "lon": 77.2385}, "W": {"lat": 28.5660, "lon": 77.2367}}},
            {"id": "dl6", "name": "Mukarba Chowk", "lat": 28.7325, "lon": 77.1640,
             "approaches": {"N": {"lat": 28.7333, "lon": 77.1641}, "S": {"lat": 28.7317, "lon": 77.1639},
                            "E": {"lat": 28.7325, "lon": 77.1649}, "W": {"lat": 28.7325, "lon": 77.1631}}},
        ],
    },
    "hyderabad": {
        "name": "Hyderabad",
        "center": {"lat": 17.3850, "lon": 78.4867},
        "zoom": 12,
        "junctions": [
            {"id": "hy1", "name": "HITEC City", "lat": 17.4435, "lon": 78.3772,
             "approaches": {"N": {"lat": 17.4443, "lon": 78.3773}, "S": {"lat": 17.4427, "lon": 78.3771},
                            "E": {"lat": 17.4435, "lon": 78.3781}, "W": {"lat": 17.4435, "lon": 78.3763}}},
            {"id": "hy2", "name": "Mehdipatnam Cross", "lat": 17.3963, "lon": 78.4393,
             "approaches": {"N": {"lat": 17.3971, "lon": 78.4394}, "S": {"lat": 17.3955, "lon": 78.4392},
                            "E": {"lat": 17.3963, "lon": 78.4402}, "W": {"lat": 17.3963, "lon": 78.4384}}},
            {"id": "hy3", "name": "Punjagutta", "lat": 17.4258, "lon": 78.4501,
             "approaches": {"N": {"lat": 17.4266, "lon": 78.4502}, "S": {"lat": 17.4250, "lon": 78.4500},
                            "E": {"lat": 17.4258, "lon": 78.4510}, "W": {"lat": 17.4258, "lon": 78.4492}}},
            {"id": "hy4", "name": "Charminar", "lat": 17.3616, "lon": 78.4747,
             "approaches": {"N": {"lat": 17.3624, "lon": 78.4748}, "S": {"lat": 17.3608, "lon": 78.4746},
                            "E": {"lat": 17.3616, "lon": 78.4756}, "W": {"lat": 17.3616, "lon": 78.4738}}},
            {"id": "hy5", "name": "LB Nagar", "lat": 17.3469, "lon": 78.5526,
             "approaches": {"N": {"lat": 17.3477, "lon": 78.5527}, "S": {"lat": 17.3461, "lon": 78.5525},
                            "E": {"lat": 17.3469, "lon": 78.5535}, "W": {"lat": 17.3469, "lon": 78.5517}}},
            {"id": "hy6", "name": "Kukatpally Y", "lat": 17.4849, "lon": 78.4138,
             "approaches": {"N": {"lat": 17.4857, "lon": 78.4139}, "S": {"lat": 17.4841, "lon": 78.4137},
                            "E": {"lat": 17.4849, "lon": 78.4147}, "W": {"lat": 17.4849, "lon": 78.4129}}},
        ],
    },
}


def list_cities():
    """Return [{key, name, center, zoom}, ...] for the dropdown."""
    return [
        {"key": k, "name": v["name"], "center": v["center"], "zoom": v["zoom"],
         "junction_count": len(v["junctions"])}
        for k, v in CITIES.items()
    ]


def get_city(city_key: str):
    return CITIES.get(city_key)


def list_junctions(city_key: str):
    city = CITIES.get(city_key)
    if not city:
        return []
    return [
        {"id": j["id"], "name": j["name"], "lat": j["lat"], "lon": j["lon"],
         "city": city_key, "city_name": city["name"]}
        for j in city["junctions"]
    ]


def get_junction(city_key: str, jid: str):
    city = CITIES.get(city_key)
    if not city:
        return None
    for j in city["junctions"]:
        if j["id"] == jid:
            return {**j, "city": city_key, "city_name": city["name"]}
    return None


def find_junction_anywhere(jid: str):
    """Find a junction by id across all cities."""
    for ck, c in CITIES.items():
        for j in c["junctions"]:
            if j["id"] == jid:
                return {**j, "city": ck, "city_name": c["name"]}
    return None


def all_junction_ids():
    return [(ck, j["id"]) for ck, c in CITIES.items() for j in c["junctions"]]
