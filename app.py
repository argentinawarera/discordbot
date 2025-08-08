from flask import Flask, request, send_from_directory
import discord
import threading
import os
import uuid
import asyncio
from datetime import datetime

# 🔧 Configuración
TOKEN = os.getenv("DISCORD_TOKEN")

intents = discord.Intents.default()
client = discord.Client(intents=intents)
app = Flask(__name__)

# 🧾 Página del formulario
@app.route('/')
def formulario():
    return send_from_directory('.', 'formulario.html')

# 📤 Envío del comunicado
@app.route('/enviar', methods=['POST'])
def enviar():
    mensaje = request.form.get('mensaje')
    archivo = request.files.get('documento')
    canal_id = request.form.get('channel_id')

    # 🚫 Validación
    if not canal_id:
        return "⚠️ Faltan datos: ingresá el ID del canal.", 400
    if not mensaje and (not archivo or not archivo.filename):
        return "⚠️ Faltan datos: escribí un mensaje o subí un archivo.", 400

    archivo_path = None
    if archivo and archivo.filename:
        nombre_archivo = archivo.filename or f"archivo_{uuid.uuid4().hex}.pdf"
        archivo_path = os.path.join("temp", nombre_archivo)
        archivo.save(archivo_path)

    async def enviar_discord():
        canal = client.get_channel(int(canal_id))
        if canal:
            if archivo_path and mensaje:
                mensaje_enviado = await canal.send(content=mensaje, file=discord.File(archivo_path))
            elif archivo_path:
                mensaje_enviado = await canal.send(file=discord.File(archivo_path))
            elif mensaje:
                mensaje_enviado = await canal.send(content=mensaje)
            await mensaje_enviado.add_reaction("✅")
            print(f"📨 Comunicado enviado a las {datetime.now().strftime('%H:%M:%S')}")
        else:
            print("❌ Canal no encontrado. Verificá el ID.")

    asyncio.run_coroutine_threadsafe(enviar_discord(), client.loop)
    return "✅ Comunicado enviado correctamente."

# 🧵 Hilo para ejecutar el bot de Discord
def iniciar_bot():
    client.run(TOKEN)

# 🧨 Crear carpeta temporal si no existe
if not os.path.exists("temp"):
    os.makedirs("temp")

# 🚀 Iniciar bot en un hilo separado
bot_thread = threading.Thread(target=iniciar_bot)
bot_thread.start()

# 🌐 Iniciar servidor Flask en Render
if __name__ == '__main__':
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)


