import streamlit as st
import tensorflow as tf
import numpy as np
import json

# Configuración de la página
st.set_page_config(page_title="HelpDesk AI - Enrutador de Tickets", page_icon="🎫")

# Cargar modelo y etiquetas
@st.cache_resource
def cargar_recursos():
    modelo = tf.keras.models.load_model("modelo.keras")
    with open("clases.json", "r", encoding="utf-8") as f:
        clases = json.load(f)
    return modelo, clases

modelo, clases = cargar_recursos()

# Protocolos de valor agregado por categoría
protocolos = {
    "Problemas con Tarjeta": {
        "departamento": "Soporte de Tarjetas y Fraude",
        "prioridad": "🔴 ALTA (Urgente)",
        "respuesta": "Estimado cliente, hemos bloqueado preventivamente su plástico por seguridad y emitido una orden de reposición sin costo. Recibirá su nueva tarjeta en 48 horas hábiles."
    },
    "Cambio de PIN / Seguridad": {
        "departamento": "Seguridad Bancaria",
        "prioridad": "🟡 MEDIA",
        "respuesta": "Estimado cliente, puede restablecer su PIN de forma inmediata ingresando a nuestra App Móvil en la sección 'Configuración de Tarjeta > Cambiar PIN' con su código token."
    },
    "Transferencias y Pagos": {
        "departamento": "Operaciones y Pagos",
        "prioridad": "🟡 MEDIA",
        "respuesta": "Estimado cliente, estamos verificando el estado de su transferencia en la red interbancaria. El tiempo máximo de acreditación es de 24 horas."
    },
    "Reembolsos y Disputas": {
        "departamento": "Aclaraciones y Contracargos",
        "prioridad": "🔴 ALTA",
        "respuesta": "Estimado cliente, hemos abierto el folio de disputa por el cargo no reconocido o duplicado. El abono temporal se verá reflejado en su cuenta en un lapso de 72 horas."
    },
    "Consulta de Saldo / Límites": {
        "departamento": "Atención General al Cliente",
        "prioridad": "🟢 BAJA",
        "respuesta": "Estimado cliente, le recordamos que puede consultar su saldo actual y modificar sus límites diarios de compra directamente desde su banca en línea."
    }
}

# Interfaz de usuario
st.title("🎫 HelpDesk AI: Enrutador Inteligente de Tickets")
st.write("Ingrese el correo o mensaje del cliente (en inglés) para clasificarlo, asignar prioridad y generar una respuesta automática.")

ticket_usuario = st.text_area("Contenido del ticket o correo:", placeholder="Ej: My card is not working at the supermarket...")

if st.button("Analizar y Enrutar Ticket"):
    if ticket_usuario.strip() == "":
        st.warning("Por favor, ingrese el texto del ticket antes de analizar.")
    else:
        # Inferencia
        prediccion = modelo.predict(tf.constant([ticket_usuario]))
        indice = np.argmax(prediccion[0])
        confianza = float(np.max(prediccion[0])) * 100
        categoria = clases[indice]
        info = protocolos[categoria]

        # Mostrar resultados
        st.success(f"**Categoría Detectada:** {categoria} ({confianza:.1f}% de confianza)")
        
        col1, col2 = st.columns(2)
        col1.metric("Departamento Asignado", info["departamento"])
        col2.metric("Nivel de Prioridad", info["prioridad"])

        st.subheader("✉️ Respuesta Sugerida (Lista para enviar)")
        st.text_area("Copiar respuesta:", value=info["respuesta"], height=120)