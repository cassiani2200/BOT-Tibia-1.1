# ⚔ TibiaBot OT v1.0
Bot para OT Server de Tibia 7.4 / 7.6 — Python + GUI

---

## Instalación

1. Instala Python 3.10+ desde https://python.org
2. Abre una terminal (cmd) en esta carpeta y ejecuta:

```
pip install -r requirements.txt
```

3. Ejecuta el bot:

```
python bot.py
```

> ⚠️ Ejecuta como **Administrador** para que pymem pueda leer la memoria.

---

## Uso

1. Abre tu cliente Tibia (OT Server).
2. Asigna tus spells de curación/mana/ataque a hotkeys F1–F12 dentro del cliente.
3. Abre el bot y presiona **Conectar**.
4. Ve a cada pestaña y configura las hotkeys y porcentajes.
5. Presiona **▶ INICIAR** o usa `Ctrl+F12` para activar/desactivar.

---

## Pestañas

### 💊 Healing
- **Auto-heal**: presiona la hotkey cuando HP baja del % configurado.
- **Auto-mana**: presiona la hotkey cuando MP baja del % configurado.

### ⚔️ Ataque
- **Auto-ataque**: envía la hotkey de spell ofensivo cada X segundos.

### 📋 Log
- Muestra en tiempo real las acciones del bot.

---

## Ajustar Offsets

Si el bot no lee tus stats correctamente, los offsets de memoria deben
ajustarse según tu versión del cliente. Edita la sección `OFFSETS` en
`bot.py` con los valores correctos para tu cliente OT:

```python
OFFSETS = {
    "hp":       0x00664B20,   # <-- cambia estos valores
    "hp_max":   0x00664B24,
    ...
}
```

Herramientas como **Cheat Engine** te permiten encontrar los offsets
correctos para tu cliente específico.

---

## Hotkey global
`Ctrl + F12` inicia/detiene el bot desde cualquier ventana.
