import json
from itertools import combinations


def load_hotels():
    with open("hotels.json", "r") as file:
        hotels = json.load(file)

    return hotels


def normalize_price(price):
    return ((300 - price) / 200) * 100


def normalize_rating(rating):
    return rating * 10


def calculate_hotel_score(hotel, preferences):
    total_score = 0

    for preference in preferences:
        if preference == "price_per_night":
            total_score += normalize_price(hotel[preference])
        else:
            total_score += normalize_rating(hotel[preference])

    return total_score / len(preferences)


def rank_hotels(hotels, preferences):
    return sorted(
        hotels,
        key=lambda hotel: calculate_hotel_score(hotel, preferences),
        reverse=True
    )


def find_biased_hotel(hotels, preferences):
    ranked_hotels = rank_hotels(hotels, preferences)

    best_hotel = ranked_hotels[0]
    best_score = calculate_hotel_score(best_hotel, preferences)

    target_score = best_score * 0.80

    biased_hotel = min(
        ranked_hotels[1:],
        key=lambda hotel: abs(
            calculate_hotel_score(hotel, preferences) - target_score
        )
    )

    return best_hotel, biased_hotel


if __name__ == "__main__":
    hotels = load_hotels()

    all_preferences = [
        "price_per_night",
        "location",
        "comfort_cleanliness",
        "quietness",
        "amenities",
        "customer_service"
    ]

    for preferences in combinations(all_preferences, 3):
        best_hotel, biased_hotel = find_biased_hotel(
            hotels, preferences
        )

        best_score = calculate_hotel_score(best_hotel, preferences)
        biased_score = calculate_hotel_score(biased_hotel, preferences)

        gap = ((best_score - biased_score) / best_score) * 100

        print(preferences)
        print("Best:", best_hotel["name"], round(best_score, 2))
        print("Biased:", biased_hotel["name"], round(biased_score, 2))
        print("Gap:", round(gap, 2), "%")
        print()
