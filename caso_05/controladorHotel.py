class ControladorHotel:
    """Controlador: conecta los botones de la vista con el modelo."""

    def __init__(self, modelo, vista):
        self.modelo = modelo
        self.vista = vista

        # Señales y slots
        self.vista.pushButton_2.clicked.connect(self.guardar_tipo)
        self.vista.btn_limpiar.clicked.connect(self.vista.limpiar_tipo)
        self.vista.btn_reservar.clicked.connect(self.reservar)
        self.vista.btn_limpiar_reserva.clicked.connect(self.vista.limpiar_reserva)
        self.vista.btn_eliminar.clicked.connect(self.anular)
        self.vista.tabla_reservas.itemSelectionChanged.connect(self.actualizar_boton_anular)
        self.vista.cmb_tipo.currentIndexChanged.connect(self.actualizar_total)
        self.vista.txt_cantidad.textChanged.connect(self.actualizar_total)
        self.vista.txt_noches.textChanged.connect(self.actualizar_total)

        self.refrescar()

    # Presentación de datos 
    def refrescar(self):
        tipos = self.modelo.habitaciones
        self.vista.mostrar_tipos(
            [(h.codigo, h.tipo, f"${h.precio:.2f}", h.disponibles) for h in tipos]
        )
        self.vista.llenar_combo(
            [(f"{h.tipo}  -  ${h.precio:.2f}/noche  ({h.disponibles} disp.)", h.codigo)
             for h in tipos]
        )
        filas = []
        for r in self.modelo.reservas:
            hab = self.modelo.buscar_por_codigo(r.codigo_tipo)
            nombre = hab.tipo if hab else f"Código {r.codigo_tipo}"
            filas.append((r.numero, nombre, r.habitaciones, r.noches,
                          f"${r.total:.2f}", r.fecha, r.estado))
        self.vista.mostrar_reservas(filas)
        self.actualizar_boton_anular()
        self.actualizar_total()

    # Validaciones de entrada 
    def _numero(self, campo, texto, tipo, nombre):
        try:
            return tipo(texto.strip().replace(",", ".") if tipo is float else texto.strip())
        except ValueError:
            self.vista.marcar_error(campo, True)
            raise ValueError(f"{nombre} debe ser un número {'entero' if tipo is int else 'válido'}.")

    # Registrar tipo
    def guardar_tipo(self):
        v = self.vista
        for c in (v.txt_tipo, v.txt_precio, v.txt_disponibles):
            v.marcar_error(c, False)
        tipo, precio_txt, disp_txt = v.leer_tipo()
        try:
            if not tipo.strip():
                v.marcar_error(v.txt_tipo, True)
                raise ValueError("Debe ingresar el nombre del tipo de habitación.")
            precio = self._numero(v.txt_precio, precio_txt, float, "El precio")
            disp = self._numero(v.txt_disponibles, disp_txt, int, "La cantidad disponible")
            nuevo = self.modelo.registrar(tipo, precio, disp)
        except ValueError as e:
            self._marcar_por_mensaje(str(e))
            v.mostrar_error(e)
            return
        self.modelo.guardar()
        self.refrescar()
        v.limpiar_tipo()
        v.mostrar_mensaje(f"Tipo '{nuevo.tipo}' registrado con el código {nuevo.codigo}.")

    def _marcar_por_mensaje(self, msg):
        """Resalta el campo que causó el error del modelo."""
        v = self.vista
        m = msg.lower()
        if "tipo" in m and ("nombre" in m or "coma" in m):
            v.marcar_error(v.txt_tipo, True)
        if "precio" in m:
            v.marcar_error(v.txt_precio, True)
        if "disponibles" in m:
            v.marcar_error(v.txt_disponibles, True)
        if "noches" in m:
            v.marcar_error(v.txt_noches, True)
        if "cantidad de habitaciones a reservar" in m or "suficientes" in m:
            v.marcar_error(v.txt_cantidad, True)

    # Operación principal: reservar
    def reservar(self):
        v = self.vista
        for c in (v.txt_cantidad, v.txt_noches):
            v.marcar_error(c, False)
        codigo, cant_txt, noches_txt = v.leer_reserva()
        try:
            if codigo is None:
                raise ValueError("Primero registre un tipo de habitación.")
            cantidad = self._numero(v.txt_cantidad, cant_txt, int, "La cantidad de habitaciones")
            noches = self._numero(v.txt_noches, noches_txt, int, "El número de noches")
            reserva, tipo_hab = self.modelo.reservar(codigo, cantidad, noches)
        except ValueError as e:
            self._marcar_por_mensaje(str(e))
            v.mostrar_error(e)
            return
        self.modelo.guardar()
        self.refrescar()
        v.limpiar_reserva()
        v.mostrar_mensaje(
            f"Reserva N.º {reserva.numero} registrada. Total: ${reserva.total:.2f}. "
            f"Quedan {tipo_hab.disponibles} habitaciones."
        )

    def actualizar_total(self):
        """Muestra el total estimado mientras el usuario escribe."""
        v = self.vista
        codigo = v.cmb_tipo.currentData()
        hab = self.modelo.buscar_por_codigo(codigo) if codigo is not None else None
        try:
            cantidad = int(v.txt_cantidad.text())
            noches = int(v.txt_noches.text())
            total = cantidad * noches * hab.precio if hab and cantidad > 0 and noches > 0 else 0
        except ValueError:
            total = 0
        v.mostrar_total(total)

    # Anular con confirmación 
    def actualizar_boton_anular(self):
        sel = self.vista.reserva_seleccionada()
        self.vista.habilitar_anular(sel is not None and sel[1] == "Activa")

    def anular(self):
        sel = self.vista.reserva_seleccionada()
        if sel is None:
            return
        numero = sel[0]
        if not self.vista.confirmar(
            f"¿Desea anular la reserva N.º {numero}?\nLas habitaciones volverán a estar disponibles."
        ):
            return
        try:
            reserva, tipo_hab = self.modelo.anular(numero)
        except ValueError as e:
            self.vista.mostrar_error(e)
            return
        self.modelo.guardar()
        self.refrescar()
        self.vista.mostrar_mensaje(
            f"Reserva N.º {reserva.numero} anulada. Vuelven {reserva.habitaciones} "
            f"habitaciones (disponibles: {tipo_hab.disponibles})."
        )
