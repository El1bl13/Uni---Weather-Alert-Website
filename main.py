import tkinter as tk
import requests

API_KEY = "4c200a152142bcc1b2604a7256afa3be"


def get_tip(temp, main_weather):
    # simple tip so the app isn't just numbers
    if main_weather == "Rain" or main_weather == "Drizzle":
        return "Take an umbrella!"
    elif temp < 5:
        return "Wear a warm coat!"
    elif temp >= 20:
        return "T-shirt weather!"
    else:
        return "Bring a light jacket just in case."


def search_weather():
    city = city_entry.get().strip()

    if city == "":
        weather_label.config(text="Please enter a city!")
        tip_label.config(text="")
        return

    url = "https://api.openweathermap.org/data/2.5/weather?q=" + city + "&appid=" + API_KEY + "&units=metric"

    try:
        response = requests.get(url)
        data = response.json()

        if "main" not in data:
            weather_label.config(text="City not found!")
            tip_label.config(text="")
        else:
            temp = data["main"]["temp"]
            description = data["weather"][0]["description"]
            weather = data["weather"][0]["main"]

            if weather == "Clear":
                emoji = "☀️"
            elif weather == "Clouds":
                emoji = "☁️"
            elif weather == "Rain":
                emoji = "🌧️"
            elif weather == "Drizzle":
                emoji = "🌦️"
            elif weather == "Thunderstorm":
                emoji = "⛈️"
            elif weather == "Snow":
                emoji = "❄️"
            else:
                emoji = "🌤️"

            weather_label.config(text=str(temp) + "°C\n" + description + " " + emoji)
            tip_label.config(text=get_tip(temp, weather))

    except:
        weather_label.config(text="Something went wrong!")
        tip_label.config(text="")


window = tk.Tk()
window.title("Weather App")
window.geometry("400x350")
window.configure(bg="#DDF8FF")

label = tk.Label(window, text="Weather App", bg="#DDF8FF")
label.pack()

city_entry = tk.Entry(window)
city_entry.pack()

search_button = tk.Button(window, text="Search", command=search_weather)
search_button.pack()

weather_label = tk.Label(window, text="", bg="#DDF8FF")
weather_label.pack()

tip_label = tk.Label(window, text="", bg="#DDF8FF")
tip_label.pack()

window.mainloop() 