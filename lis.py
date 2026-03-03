import requests


def get_dolla():
    url = "https://api.exchangerate-api.com/v4/latest/USD"
    response = requests.get(url)
    data = response.json()
    inr_rate = data["rates"]["RUB"]
    amount_in_RUB = 1 * inr_rate
    return amount_in_RUB
