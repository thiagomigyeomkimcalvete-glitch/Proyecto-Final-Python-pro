import discord
API_TEMPERATURA_URBANA1 = https://api.open-meteo.com/v1/forecast
API_TEMPERATURA_URBANA1 = https://archive-api.open-meteo.com/v1/archive
API_NIVEL_DEL_MAR1 = https://marine-api.open-meteo.com/v1/marine?latitude={LAT}&longitude={LON}&current=sea_level_height_msl
API_NIVEL_DEL_MAR2 = https://marine-api.open-meteo.com/v1/marine?latitude={LAT}&longitude={LON}&hourly=sea_level_height_msl&start_date={FECHA_INICIO}&end_date={FECHA_FIN}
API_VELOCIDAD_DEL_VIENTO1 = https://api.open-meteo.com/v1/forecast?latitude={LAT}&longitude={LON}&current=wind_speed_10m
API_VELOCIDAD_DEL_VIENTO2 = https://archive-api.open-meteo.com/v1/archive?latitude={LAT}&longitude={LON}&hourly=wind_speed_10m&start_date={FECHA_INICIO}&end_date={FECHA_FIN}











bot.run(TOKEN)
