"""Sistema basico de gestion de inventario y pedidos.

Este programa de consola permite:
- Registrar, mostrar, editar y eliminar productos.
- Registrar, mostrar, editar y eliminar pedidos.

El diseno esta organizado por funciones para facilitar mantenimiento y escalabilidad.
"""


def generar_id(lista, prefijo):
	"""Genera IDs secuenciales con prefijo (ej. PROD-001)."""
	consecutivo = len(lista) + 1
	return f"{prefijo}-{consecutivo:03d}"


def pedir_entero(mensaje, minimo=None):
	"""Solicita un entero y valida limite minimo opcional."""
	while True:
		dato = input(mensaje).strip()
		if not dato:
			print("Entrada vacia. Intenta nuevamente.")
			continue
		try:
			valor = int(dato)
			if minimo is not None and valor < minimo:
				print(f"El valor debe ser mayor o igual a {minimo}.")
				continue
			return valor
		except ValueError:
			print("Debes ingresar un numero entero valido.")


def pedir_float(mensaje, minimo=None):
	"""Solicita un numero decimal y valida limite minimo opcional."""
	while True:
		dato = input(mensaje).strip().replace(",", ".")
		if not dato:
			print("Entrada vacia. Intenta nuevamente.")
			continue
		try:
			valor = float(dato)
			if minimo is not None and valor < minimo:
				print(f"El valor debe ser mayor o igual a {minimo}.")
				continue
			return valor
		except ValueError:
			print("Debes ingresar un numero valido.")


def buscar_por_id(lista, item_id):
	"""Retorna un item por ID o None si no existe."""
	for item in lista:
		if item["id"] == item_id:
			return item
	return None


def listar_productos(productos):
	if not productos:
		print("\nNo hay productos registrados.\n")
		return

	print("\n=== LISTA DE PRODUCTOS ===")
	print("ID        | Nombre                | Precio    | Stock")
	print("-" * 56)
	for producto in productos:
		print(
			f"{producto['id']:<9} | "
			f"{producto['nombre']:<21} | "
			f"{producto['precio']:<9.2f} | "
			f"{producto['stock']}"
		)
	print()


def registrar_producto(productos):
	print("\n=== REGISTRAR PRODUCTO ===")
	nombre = input("Nombre del producto: ").strip()
	if not nombre:
		print("El nombre no puede estar vacio.")
		return

	precio = pedir_float("Precio: ", minimo=0)
	stock = pedir_entero("Stock inicial: ", minimo=0)
	nuevo_producto = {
		"id": generar_id(productos, "PROD"),
		"nombre": nombre,
		"precio": precio,
		"stock": stock,
	}
	productos.append(nuevo_producto)
	print(f"Producto registrado con ID {nuevo_producto['id']}.\n")


def editar_producto(productos):
	print("\n=== EDITAR PRODUCTO ===")
	if not productos:
		print("No hay productos para editar.\n")
		return

	listar_productos(productos)
	producto_id = input("Ingresa el ID del producto a editar: ").strip().upper()
	producto = buscar_por_id(productos, producto_id)
	if not producto:
		print("Producto no encontrado.\n")
		return

	nuevo_nombre = input(f"Nuevo nombre [{producto['nombre']}]: ").strip()
	nuevo_precio_txt = input(f"Nuevo precio [{producto['precio']}]: ").strip()
	nuevo_stock_txt = input(f"Nuevo stock [{producto['stock']}]: ").strip()

	if nuevo_nombre:
		producto["nombre"] = nuevo_nombre

	if nuevo_precio_txt:
		try:
			nuevo_precio = float(nuevo_precio_txt.replace(",", "."))
			if nuevo_precio < 0:
				raise ValueError
			producto["precio"] = nuevo_precio
		except ValueError:
			print("Precio invalido. Se mantiene el valor anterior.")

	if nuevo_stock_txt:
		try:
			nuevo_stock = int(nuevo_stock_txt)
			if nuevo_stock < 0:
				raise ValueError
			producto["stock"] = nuevo_stock
		except ValueError:
			print("Stock invalido. Se mantiene el valor anterior.")

	print("Producto actualizado correctamente.\n")


def eliminar_producto(productos, pedidos):
	print("\n=== ELIMINAR PRODUCTO ===")
	if not productos:
		print("No hay productos para eliminar.\n")
		return

	listar_productos(productos)
	producto_id = input("Ingresa el ID del producto a eliminar: ").strip().upper()
	producto = buscar_por_id(productos, producto_id)
	if not producto:
		print("Producto no encontrado.\n")
		return

	for pedido in pedidos:
		if pedido["producto_id"] == producto_id:
			print("No se puede eliminar: el producto esta asociado a pedidos existentes.\n")
			return

	productos.remove(producto)
	print("Producto eliminado correctamente.\n")


def listar_pedidos(pedidos):
	if not pedidos:
		print("\nNo hay pedidos registrados.\n")
		return

	print("\n=== LISTA DE PEDIDOS ===")
	print("ID        | Producto  | Cliente              | Cantidad | Estado")
	print("-" * 70)
	for pedido in pedidos:
		print(
			f"{pedido['id']:<9} | "
			f"{pedido['producto_id']:<9} | "
			f"{pedido['cliente']:<20} | "
			f"{pedido['cantidad']:<8} | "
			f"{pedido['estado']}"
		)
	print()


def registrar_pedido(productos, pedidos):
	print("\n=== REGISTRAR PEDIDO ===")
	if not productos:
		print("No puedes registrar pedidos sin productos en inventario.\n")
		return

	listar_productos(productos)
	producto_id = input("ID del producto: ").strip().upper()
	producto = buscar_por_id(productos, producto_id)
	if not producto:
		print("Producto no encontrado.\n")
		return

	cliente = input("Nombre del cliente: ").strip()
	if not cliente:
		print("El nombre del cliente no puede estar vacio.\n")
		return

	cantidad = pedir_entero("Cantidad solicitada: ", minimo=1)
	if cantidad > producto["stock"]:
		print("Stock insuficiente para registrar el pedido.\n")
		return

	producto["stock"] -= cantidad
	nuevo_pedido = {
		"id": generar_id(pedidos, "PED"),
		"producto_id": producto_id,
		"cliente": cliente,
		"cantidad": cantidad,
		"estado": "pendiente",
	}
	pedidos.append(nuevo_pedido)
	print(f"Pedido registrado con ID {nuevo_pedido['id']}.\n")


def editar_pedido(productos, pedidos):
	print("\n=== EDITAR PEDIDO ===")
	if not pedidos:
		print("No hay pedidos para editar.\n")
		return

	listar_pedidos(pedidos)
	pedido_id = input("Ingresa el ID del pedido a editar: ").strip().upper()
	pedido = buscar_por_id(pedidos, pedido_id)
	if not pedido:
		print("Pedido no encontrado.\n")
		return

	producto = buscar_por_id(productos, pedido["producto_id"])
	if not producto:
		print("El producto asociado ya no existe. Operacion no permitida.\n")
		return

	nuevo_cliente = input(f"Nuevo cliente [{pedido['cliente']}]: ").strip()
	nuevo_estado = input(f"Nuevo estado [{pedido['estado']}]: ").strip().lower()
	nueva_cantidad_txt = input(f"Nueva cantidad [{pedido['cantidad']}]: ").strip()

	if nuevo_cliente:
		pedido["cliente"] = nuevo_cliente

	if nuevo_estado:
		pedido["estado"] = nuevo_estado

	if nueva_cantidad_txt:
		try:
			nueva_cantidad = int(nueva_cantidad_txt)
			if nueva_cantidad <= 0:
				raise ValueError

			diferencia = nueva_cantidad - pedido["cantidad"]
			if diferencia > 0 and diferencia > producto["stock"]:
				print("No hay stock suficiente para aumentar la cantidad del pedido.")
			else:
				# Ajusta inventario segun el cambio de cantidad.
				producto["stock"] -= diferencia
				pedido["cantidad"] = nueva_cantidad
		except ValueError:
			print("Cantidad invalida. Se mantiene el valor anterior.")

	print("Pedido actualizado correctamente.\n")


def eliminar_pedido(productos, pedidos):
	print("\n=== ELIMINAR PEDIDO ===")
	if not pedidos:
		print("No hay pedidos para eliminar.\n")
		return

	listar_pedidos(pedidos)
	pedido_id = input("Ingresa el ID del pedido a eliminar: ").strip().upper()
	pedido = buscar_por_id(pedidos, pedido_id)
	if not pedido:
		print("Pedido no encontrado.\n")
		return

	producto = buscar_por_id(productos, pedido["producto_id"])
	if producto:
		# Al eliminar el pedido, la cantidad reservada regresa al inventario.
		producto["stock"] += pedido["cantidad"]

	pedidos.remove(pedido)
	print("Pedido eliminado correctamente.\n")


def menu_inventario(productos, pedidos):
	while True:
		print("=== MENU INVENTARIO ===")
		print("1. Registrar producto")
		print("2. Mostrar productos")
		print("3. Editar producto")
		print("4. Eliminar producto")
		print("5. Volver al menu principal")

		opcion = input("Selecciona una opcion: ").strip()
		if opcion == "1":
			registrar_producto(productos)
		elif opcion == "2":
			listar_productos(productos)
		elif opcion == "3":
			editar_producto(productos)
		elif opcion == "4":
			eliminar_producto(productos, pedidos)
		elif opcion == "5":
			break
		else:
			print("Opcion invalida.\n")


def menu_pedidos(productos, pedidos):
	while True:
		print("=== MENU PEDIDOS ===")
		print("1. Registrar pedido")
		print("2. Mostrar pedidos")
		print("3. Editar pedido")
		print("4. Eliminar pedido")
		print("5. Volver al menu principal")

		opcion = input("Selecciona una opcion: ").strip()
		if opcion == "1":
			registrar_pedido(productos, pedidos)
		elif opcion == "2":
			listar_pedidos(pedidos)
		elif opcion == "3":
			editar_pedido(productos, pedidos)
		elif opcion == "4":
			eliminar_pedido(productos, pedidos)
		elif opcion == "5":
			break
		else:
			print("Opcion invalida.\n")


def main():
	productos = []
	pedidos = []

	while True:
		print("=== SISTEMA DE GESTION ===")
		print("1. Gestionar inventario")
		print("2. Gestionar pedidos")
		print("3. Ver resumen general")
		print("4. Salir")

		opcion = input("Selecciona una opcion: ").strip()
		if opcion == "1":
			menu_inventario(productos, pedidos)
		elif opcion == "2":
			menu_pedidos(productos, pedidos)
		elif opcion == "3":
			print("\n=== RESUMEN GENERAL ===")
			print(f"Total productos: {len(productos)}")
			print(f"Total pedidos: {len(pedidos)}\n")
		elif opcion == "4":
			print("Saliendo del sistema...")
			break
		else:
			print("Opcion invalida.\n")


if __name__ == "__main__":
	main()
