import requests
import urllib.parse
import sys

# --- Configuración de la API ---
# REEMPLAZA ESTO CON TU PROPIA API KEY VÁLIDA DE GRAPHHOPPER
API_KEY = "1c60a154-37e9-4235-a622-8fc41d0b59e3" 

URL_GEOCODIFICAR = "https://graphhopper.com/api/1/geocode?"
URL_RUTA = "https://graphhopper.com/api/1/route?"

# --- Diccionario de Traducciones ---
DICC_TRADUCCIONES = {
    "Continue": "Continúe",
    "Turn right": "Gire a la derecha",
    "Turn left": "Gire a la izquierda",
    "Turn sharp right": "Gire fuertemente a la derecha",
    "Turn sharp left": "Gire fuertemente a la izquierda",
    "Turn slight right": "Gire ligeramente a la derecha",
    "Turn slight left": "Gire ligeramente a la izquierda",
    "Keep right": "Manténgase a la derecha",
    "Keep left": "Manténgase a la izquierda",
    "Enter roundabout": "Entre a la rotonda",
    "Leave roundabout": "Salga de la rotonda",
    "Arrive at destination": "Llegue a su destino",
    "onto": "hacia",
    "and drive toward": "y conduzca hacia"
}

def traducir(texto_original):
    """Traduce un texto de instrucción usando el diccionario."""
    texto_traducido = texto_original
    for eng, esp in DICC_TRADUCCIONES.items():
        texto_traducido = texto_traducido.replace(eng, esp)
    return texto_traducido

def obtener_coordenadas(direccion):
    """Busca las coordenadas (lat, lon) de una dirección."""
    params = {
        'q': direccion,
        'limit': 1,
        'locale': 'es',
        'key': API_KEY
    }
    try:
        respuesta = requests.get(URL_GEOCODIFICAR, params=params)
        
        if respuesta.status_code == 401:
            print("\n*** ERROR: Tu API Key no es válida o ha expirado. ***")
            return None
        
        datos = respuesta.json()
        
        if respuesta.status_code == 200 and datos.get('hits'):
            punto = datos['hits'][0]['point']
            print(f"URL de API de Geocodificación para {direccion} (Tipo: {datos['hits'][0].get('osm_key', 'N/A')}): {respuesta.url}")
            return f"{punto['lat']},{punto['lng']}"
        else:
            print(f"Error al geocodificar '{direccion}'. No se encontró la ubicación.")
            return None
            
    except Exception as e:
        print(f"Error de conexión al geocodificar: {e}")
        return None

def obtener_ruta(origen_coords, destino_coords, perfil_vehiculo):
    """Calcula la ruta entre dos puntos."""
    params_ruta = {
        "point": [origen_coords, destino_coords],
        "vehicle": perfil_vehiculo,
        "locale": "es",
        "instructions": "true",
        "points_encoded": "false",
        "key": API_KEY
    }
    
    try:
        respuesta_ruta = requests.get(URL_RUTA, params=params_ruta)
        datos_ruta = respuesta_ruta.json()
        
        print(f"Estado de API de Rutas: {respuesta_ruta.status_code}")
        print(f"URL de API de Rutas: {respuesta_ruta.url}")

        if respuesta_ruta.status_code == 200 and "paths" in datos_ruta:
            return datos_ruta["paths"][0] # Devuelve el primer camino encontrado
        else:
            print(f"Error al calcular la ruta: {datos_ruta.get('message', 'Ruta no encontrada')}")
            
            
    except Exception as e:
        print(f"Error de conexión al solicitar la ruta: {e}")
        return None

def main():
    """Función principal del programa."""
    
    if "TU_API_KEY_VA_AQUI" in API_KEY:
        print("Error: Debes reemplazar 'TU_API_KEY_VA_AQUI' con tu clave real de GraphHopper.")
        sys.exit(1)

    while True:
        print("\n" + "="*50)
        print(" Perfiles de vehículo disponibles en Graphhopper:")
        print(" automóvil, bicicleta, a pie")
        print(" (también puede usar: car, bike, foot)")
        print("="*50)
        print(" Escriba 'salir' o 's' para terminar el programa")
        print("="*50)

        modo_transporte = input("Ingrese un perfil de vehículo: ").strip().lower()

        # Requerimiento: Implementar opción para salir
        if modo_transporte == "salir" or modo_transporte == "s":
            print("\nGracias por usar la tueniwuan rutas GPS.")
            break 

        # Traducción de perfiles de vehículo
        if modo_transporte == "automovil":
            modo_transporte = "car"
        elif modo_transporte == "bicicleta":
            modo_transporte = "bike"
        elif modo_transporte == "a pie":
            modo_transporte = "foot"

        if modo_transporte not in ["car", "bike", "foot"]:
            print("Perfil de vehículo no válido. Intente nuevamente.")
            continue

        print(f"Vehículo seleccionado: {modo_transporte}")

        # Requerimiento: Traducir textos de interacción
        loc_origen = input("Ubicación de inicio: ")
        loc_destino = input("Destino: ")

        # --- Geocodificación ---
        coords_origen = obtener_coordenadas(loc_origen)
        if not coords_origen:
            continue # Vuelve al inicio del bucle

        coords_destino = obtener_coordenadas(loc_destino)
        if not coords_destino:
            continue # Vuelve al inicio del bucle

        # --- Cálculo de Ruta ---
        print("\nCalculando ruta...")
        ruta = obtener_ruta(coords_origen, coords_destino, modo_transporte)

        if ruta:
            # --- Requerimiento: Formato de dos decimales ---
            total_km = ruta["distance"] / 1000
            total_millas = total_km * 0.621371
            total_ms = ruta["time"]
            
            # Formateo de tiempo a HH:MM:SS
            segundos_tot = int(total_ms / 1000)
            minutos_tot, segundos = divmod(segundos_tot, 60)
            horas_tot, minutos = divmod(minutos_tot, 60)
            
            print("\n" + "="*50)
            print(" RESULTADOS DEL VIAJE")
            print(f"Direcciones desde {loc_origen} hasta {loc_destino} en {modo_transporte}")
            print("="*50)
            print(f"Distancia recorrida: {total_millas:.2f} millas / {total_km:.2f} km")
            print(f"Duración del viaje: {horas_tot:02}:{minutos:02}:{segundos:02}")
            print("="*50)

            # --- Requerimiento: Narrativa del viaje en español ---
            print("\nInstrucciones detalladas del viaje:")
            
            instrucciones = ruta.get("instructions", [])
            for i, paso in enumerate(instrucciones):
                dist_km_paso = paso['distance'] / 1000
                dist_millas_paso = dist_km_paso * 0.621371
                
                # Aplicar traducción y formato
                instruccion_texto = traducir(paso['text'])
                print(f" {i+1}. {instruccion_texto} ({dist_km_paso:.2f} km / {dist_millas_paso:.2f} millas)")

# --- Punto de entrada ---
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nPrograma interrumpido por el usuario.")