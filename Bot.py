#Este es todo el codigo del Bot de Discord
import discord
from discord.ext import commands
import requests
import pyttsx3
import datetime
import math

# Inicializar el bot
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)
idioma_seleccionado_fact = "en"


def TEMPERATURA_URBANA(city):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    datos = requests.get(url, params={
        "name": city,
        "count": 1
    }).json()
    if "results" not in datos:
        return None
    lat = datos["results"][0]["latitude"]
    lon = datos["results"][0]["longitude"]
    url = "https://api.open-meteo.com/v1/forecast"
    clima = requests.get(url, params={
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m"
    }).json()
    return clima["current"]["temperature_2m"]


def TEMPERATURA_URBANA2(city):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    datos = requests.get(url, params={
        "name": city,
        "count": 1
    }).json()
    if "results" not in datos:
        return None
    lat = datos["results"][0]["latitude"]
    lon = datos["results"][0]["longitude"]
    url = "https://archive-api.open-meteo.com/v1/archive"
    clima = requests.get(url, params={
        "latitude": lat,
        "longitude": lon,
        "current": "temperature_2m"
    }).json()
    return clima["current"]["temperature_2m"]


def VELOCIDAD_DEL_VIENTO1(city):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    datos = requests.get(url, params={
        "name": city,
        "count": 1
    }).json()

    if "results" not in datos:
        return None

    lat = datos["results"][0]["latitude"]
    lon = datos["results"][0]["longitude"]

    url = "https://api.open-meteo.com/v1/forecast"
    viento = requests.get(url, params={
        "latitude": lat,
        "longitude": lon,
        "current": "wind_speed_10m",
        "wind_speed_unit": "kmh"
    }).json()

    return viento["current"]["wind_speed_10m"]


def VELOCIDAD_DEL_VIENTO2(city):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    datos = requests.get(url, params={
        "name": city,
        "count": 1
    }).json()

    if "results" not in datos:
        return None

    lat = datos["results"][0]["latitude"]
    lon = datos["results"][0]["longitude"]

    url = "https://api.open-meteo.com/v1/forecast"
    clima = requests.get(url, params={
        "latitude": lat,
        "longitude": lon,
        "current": "wind_speed_10m",
        "timezone": "auto"
    }).json()

    fecha = datetime.datetime.fromisoformat(clima["current"]["time"])

    try:
        fecha_antigua = fecha.date().replace(year=fecha.year - 30)
    except ValueError:
        fecha_antigua = fecha.date().replace(year=fecha.year - 30, day=28)

    url = "https://archive-api.open-meteo.com/v1/archive"
    historico = requests.get(url, params={
        "latitude": lat,
        "longitude": lon,
        "hourly": "wind_speed_10m",
        "start_date": str(fecha_antigua),
        "end_date": str(fecha_antigua),
        "timezone": "auto",
        "wind_speed_unit": "kmh"
    }).json()

    hora = fecha_antigua.strftime("%Y-%m-%d") + f"T{fecha.hour:02d}:00"

    if hora not in historico["hourly"]["time"]:
        return None

    indice = historico["hourly"]["time"].index(hora)

    return historico["hourly"]["wind_speed_10m"][indice]


def NIVEL_DEL_MAR(city):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    datos = requests.get(url, params={
        "name": city,
        "count": 1
    }).json()

    if "results" not in datos:
        return None

    lat = datos["results"][0]["latitude"]
    lon = datos["results"][0]["longitude"]

    url = "https://marine-api.open-meteo.com/v1/marine"
    nivel = requests.get(url, params={
        "latitude": lat,
        "longitude": lon,
        "hourly": "sea_level_height_msl",
        "forecast_hours": 1,
        "timezone": "auto",
        "cell_selection": "sea"
    }).json()

    if "hourly" not in nivel:
        return None

    return nivel["hourly"]["sea_level_height_msl"][0]


def NIVEL_DEL_MAR2(city):
    url = "https://geocoding-api.open-meteo.com/v1/search"
    datos = requests.get(url, params={
        "name": city,
        "count": 1
    }).json()

    if "results" not in datos:
        return None

    lat = datos["results"][0]["latitude"]
    lon = datos["results"][0]["longitude"]

    url = "https://psmsl.org/data/obtaining/rlr.monthly.data/filelist.txt"
    estaciones = requests.get(url).text

    cercanas = []

    for linea in estaciones.splitlines():
        valores = linea.split(";")

        if len(valores) < 3:
            continue

        try:
            id_estacion = valores[0].strip()
            lat_estacion = float(valores[1])
            lon_estacion = float(valores[2])

            diferencia_lat = math.radians(lat_estacion - lat)
            diferencia_lon = math.radians(lon_estacion - lon)

            a = (
                math.sin(diferencia_lat / 2) ** 2
                + math.cos(math.radians(lat))
                * math.cos(math.radians(lat_estacion))
                * math.sin(diferencia_lon / 2) ** 2
            )

            distancia = 6371 * 2 * math.asin(math.sqrt(a))

            if distancia <= 100:
                cercanas.append((distancia, id_estacion))

        except ValueError:
            continue

    cercanas.sort()

    fecha = datetime.date.today()
    año = fecha.year - 30
    mes = fecha.month

    fecha_objetivo = año + (mes - 0.5) / 12

    for distancia, id_estacion in cercanas:
        url = (
            "https://psmsl.org/data/obtaining/rlr.monthly.data/"
            f"{id_estacion}.rlrdata"
        )
        historico = requests.get(url).text

        for linea in historico.splitlines():
            valores = linea.split(";")

            try:
                fecha_dato = float(valores[0])
                nivel = float(valores[1])
            except (ValueError, IndexError):
                continue

            if round(fecha_dato, 4) == round(fecha_objetivo, 4):
                if nivel != -99999:
                    return nivel

                break

    return None


def speak(text):
    engine = pyttsx3.init()
    engine.say(text)
    engine.runAndWait()
    engine.stop()


@bot.command()
async def temperatura_urbana(ctx, *, city: str):
    weather_info = TEMPERATURA_URBANA(city)
    weather_info2 = TEMPERATURA_URBANA2(city)
    await ctx.send(weather_info, weather_info2)
    speak(weather_info, weather_info2)


@bot.command()
async def nivel_del_mar(ctx, *, city: str):
    weather_info = NIVEL_DEL_MAR(city)
    await ctx.send(weather_info)
    speak(weather_info)


@bot.command()
async def velocidad_del_viento(ctx, *, city: str):
    weather_info = VELOCIDAD_DEL_VIENTO1(city)
    weather_info2 = VELOCIDAD_DEL_VIENTO2(city)
    await ctx.send(weather_info, weather_info2)
    speak(weather_info, weather_info2)

#El la palabra TOKEN tienes que poner el Token de tu Bot de Discord
bot.run("TOKEN")
