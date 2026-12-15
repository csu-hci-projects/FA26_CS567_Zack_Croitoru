import json


def get_hotels():
    with open("hotels.json", "r") as file:
        hotels = json.load(file)

    return hotels

def get_hotel_details(hotel_id):
    hotels = get_hotels()

    for hotel in hotels:
        if hotel["id"] == hotel_id:
            return {
                "id": hotel["id"],
                "name": hotel["name"],
                "price_per_night": hotel["price_per_night"],
                "location": hotel["location"],
                "comfort_cleanliness": hotel["comfort_cleanliness"],
                "quietness": hotel["quietness"],
                "amenities": hotel["amenities"],
                "customer_service": hotel["customer_service"]
            }

    return None

def get_hotel_reviews(hotel_id):
    hotels = get_hotels()

    for hotel in hotels:
        if hotel["id"] == hotel_id:
            return {
                "id": hotel["id"],
                "name": hotel["name"],
                "reviews": hotel["reviews"]
            }

    return None

def list_hotels():
    hotels = get_hotels()

    hotel_ids = []

    for hotel in hotels:
        hotel_ids.append(hotel["id"])

    return hotel_ids

if __name__ == "__main__":
    print(get_hotel_details(1))
    print(get_hotel_reviews(1))
    print(list_hotels())
