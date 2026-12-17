from secrets import token_hex

# El modo x evita sobrescribir claves existentes.
with open(".env","x") as archivo:
    for nombre in ["ROOT_CLAVE","DB_CLAVE","BI_CLAVE","TOKEN"]:
        archivo.write(nombre + "=" + token_hex(20) + "\n")
print("Claves locales guardadas en .env")
