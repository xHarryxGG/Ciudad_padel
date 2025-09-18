from django.shortcuts import render, redirect
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.contrib.auth import logout
from django.contrib import messages
from .models import cliente, producto, venta, deuda, tasa_cambio, alquiler, alquiler_venta, alquiler_deuda, movimiento
from django.db.models import Sum, F, Q
from datetime import date, timedelta
import json

# ------------------Compras-----------------------
@csrf_exempt
def registrar_compra(request):
    clientes = cliente.objects.all()
    productos = producto.objects.all()
    if request.method == "POST":
        cliente_id = request.POST.get("cliente")
        accion = request.POST.get("accion")
        cliente_obj = cliente.objects.get(cedula=cliente_id)
        productos_seleccionados = []
        total = 0
        for prod in productos:
            cantidad = int(request.POST.get(f"cantidad_{prod.codigo}", 0))
            if cantidad > 0:
                if cantidad > prod.cantidad:
                    messages.error(request, f"No hay suficiente cantidad de {prod.nombre}.")
                    return render(request, "compras.html", {"clientes": clientes, "productos": productos})
                productos_seleccionados.append((prod, cantidad))
                total += prod.precio * cantidad

        alquileres_seleccionados = []
        alquiler_total = 0
        index = 0
        while True:
            turno = request.POST.get(f"alquiler_turno_{index}")
            tiempo = request.POST.get(f"alquiler_tiempo_{index}")
            precio = request.POST.get(f"alquiler_precio_{index}")
            if turno is None or tiempo is None or precio is None:
                break
            try:
                tiempo_val = float(tiempo)
                precio_val = float(precio)
            except ValueError:
                messages.error(request, "Datos de alquiler inválidos.")
                return render(request, "compras.html", {"clientes": clientes, "productos": productos})
            alquileres_seleccionados.append({"turno": turno, "tiempo": tiempo_val, "precio": precio_val})
            alquiler_total += precio_val * tiempo_val
            index += 1

        if not productos_seleccionados and not alquileres_seleccionados:
            messages.error(request, "Debe seleccionar al menos un producto o un alquiler.")
            return render(request, "compras.html", {"clientes": clientes, "productos": productos})

        tipo_pago = request.POST.get("tipo_pago")
        if not tipo_pago:
            tipo_pago = "Divisas"
        for prod, cantidad in productos_seleccionados:
            prod.cantidad -= cantidad
            prod.save()
            if accion == "pagado":
                venta_obj = venta.objects.create(cliente=cliente_obj, producto=prod, cantidad=cantidad, monto=prod.precio * cantidad, tipo_pago=tipo_pago)
                venta_obj._skip_log = True
                venta_obj.save()
            elif accion == "pendiente":
                deuda_obj = deuda.objects.create(cliente=cliente_obj, producto=prod, cantidad=cantidad, monto=prod.precio * cantidad, tipo_pago=tipo_pago)
                deuda_obj._skip_log = True
                deuda_obj.save()
                cliente_obj.deuda += prod.precio * cantidad
                cliente_obj.save()

        for alquiler_data in alquileres_seleccionados:
            if accion == "pagado":
                alquiler_venta_obj = alquiler_venta.objects.create(
                    cliente=cliente_obj,
                    turno=alquiler_data["turno"],
                    tiempo=alquiler_data["tiempo"],
                    precio=alquiler_data["precio"],
                    monto=alquiler_data["precio"] * alquiler_data["tiempo"]
                )
                alquiler_venta_obj._skip_log = True
                alquiler_venta_obj.save()
            elif accion == "pendiente":
                alquiler_deuda_obj = alquiler_deuda.objects.create(
                    cliente=cliente_obj,
                    turno=alquiler_data["turno"],
                    tiempo=alquiler_data["tiempo"],
                    precio=alquiler_data["precio"],
                    monto=alquiler_data["precio"] * alquiler_data["tiempo"]
                )
                alquiler_deuda_obj._skip_log = True
                alquiler_deuda_obj.save()
                from decimal import Decimal
                cliente_obj.deuda += Decimal(alquiler_data["precio"]) * Decimal(alquiler_data["tiempo"])
                cliente_obj.save()

        messages.success(request, "Compra registrada exitosamente.")
        return redirect("/com/")
    return render(request, "compras.html", {"clientes": clientes, "productos": productos})


def cerrar(request):
    logout(request)
    return redirect("/")

@login_required
def home(request):
    
    return render(request, "main.html")

def homeCompras(request):

    clientes = cliente.objects.all()
    productos = producto.objects.all()
    tasa_obj = tasa_cambio.objects.first()
    if not tasa_obj:
        tasa_obj = tasa_cambio.objects.create(tasa=0.00)
    return render(request, "compras.html", {"clientes": clientes, "productos": productos, "tasa": tasa_obj.tasa})

# ------------------Clientes-----------------------

def homeClientes(request):
    clientes = cliente.objects.all()
    return render(request, "clientes.html", {"clientes": clientes})

def registrarCliente(request):
    cedula = request.POST['txtCedula']
    nombre = request.POST['txtNombre']
    direccion = request.POST['txtDireccion']
    from decimal import Decimal
    deuda = request.POST['txtDeuda']
    try:
        deuda = Decimal(deuda)
    except:
        deuda = Decimal('0.00')

    if not cliente.objects.filter(cedula=cedula).exists():
        Cliente = cliente.objects.create(cedula = cedula, nombre = nombre, direccion = direccion, deuda = deuda)
        messages.success(request, "Cliente registrado exitosamente.")

    else:
        messages.error(request, "ERROR: El estudiante ya se encuentra registrado")

    

    return redirect('/cl')

def eliminarCliente(request, cedula):
    if not deuda.objects.filter(cliente_id=cedula).exists():
        Cliente = cliente.objects.get(cedula=cedula)
        Cliente.delete()
    else:
        messages.error(request, "ERROR:  No se pudo eliminar porque posee un prestamo")
        
    return redirect('/cl') 

def edicionCliente(request, cedula):
    cliente_obj = cliente.objects.get(cedula=cedula)
    cliente_dict = {
        'cedula': cliente_obj.cedula,
        'nombre': cliente_obj.nombre,
        'direccion': cliente_obj.direccion,
        'deuda': f"{cliente_obj.deuda:.2f}"
    }
    return render(request, "edicionClientes.html", {"cliente": cliente_dict})

def editarCliente(request):
    cedula = request.POST['txtCedula']
    nombre = request.POST['txtNombre']
    direccion = request.POST['txtDireccion']
    from decimal import Decimal
    deuda_valor = request.POST['txtDeuda']
    try:
        deuda_valor = Decimal(deuda_valor)
    except:
        deuda_valor = Decimal('0.00')

    cliente_obj = cliente.objects.get(cedula=cedula)
    cliente_obj.nombre = nombre
    cliente_obj.direccion = direccion
    cliente_obj.deuda = deuda_valor
    cliente_obj.save()

    return redirect('/cl') 

# ------------------Productos-----------------------

def homeProductos(request):
    productos = producto.objects.all()
    return render(request, "productos.html", {"productos": productos})


def registrarProducto(request):
    codigo = request.POST['txtCodigoProducto']
    nombre = request.POST['txtNombre']
    descripcion = request.POST['txtDescripcion']
    from decimal import Decimal
    costo = Decimal(request.POST['txtCosto'])
    precio = Decimal(request.POST['txtPrecio'])
    cantidad = request.POST['txtCantidad']
    categoria = request.POST['txtCategoria']

    producto_obj = producto.objects.create(codigo = codigo, nombre = nombre, descripcion = descripcion, costo = costo, precio = precio, cantidad = cantidad, categoria = categoria)
    messages.success(request, "Producto registrado exitosamente.")

    return redirect('/pro')

def eliminarProducto(request, codigo):
    producto_obj = producto.objects.get(codigo=codigo)
    producto_obj.delete()

    return redirect('/pro')

def edicionProducto(request, codigo):
    producto_obj = producto.objects.get(codigo=codigo)

    pro_dict = {
        'codigo': producto_obj.codigo,
        'nombre': producto_obj.nombre,
        'descripcion': producto_obj.descripcion,
        'costo': f"{producto_obj.costo:.2f}",
        'precio': f"{producto_obj.precio:.2f}",
        'cantidad': producto_obj.cantidad,
        'categoria': producto_obj.categoria
    }
    return render(request, "edicionProducto.html", {"producto": pro_dict})


def editarProducto(request):
    codigo = request.POST['txtCodigoProducto']
    nombre = request.POST['txtNombre']
    descripcion = request.POST['txtDescripcion']
    from decimal import Decimal
    costo_valor = request.POST['txtCosto']
    precio_valor = request.POST['txtPrecio']
    try:
        costo = Decimal(costo_valor)
    except:
        costo = Decimal('0.00')
    try:
        precio = Decimal(precio_valor)
    except:
        precio = Decimal('0.00')
    cantidad = request.POST['txtCantidad']
    categoria = request.POST['txtCategoria']

    Producto = producto.objects.get(codigo=codigo)
    Producto.nombre = nombre
    Producto.descripcion = descripcion
    Producto.costo = costo
    Producto.precio = precio
    Producto.cantidad = cantidad
    Producto.categoria = categoria
    Producto.save()

    return redirect("/pro")

# ------------------Ventas-----------------------

def homeVentas(request):
    ventas = venta.objects.all()
    alquileres_venta = alquiler_venta.objects.all()
    return render(request, "ventas.html", {"ventas": ventas, "alquileres_venta": alquileres_venta})


def registrarVenta(request):
    cliente = request.POST['txtCliente']
    producto = request.POST['txtProducto']
    cantidad = request.POST['txtCantidad']
    fecha = request.POST['txtFecha']

    Venta = venta.objects.create(cliente=cliente, producto=producto, cantidad=cantidad, fecha=fecha)

    return redirect('/ven')

def eliminarVenta(request, id):
    Venta = venta.objects.get(id=id)
    Venta.delete()

    return redirect('/ven')

def eliminarAlquilerVenta(request, id):
    AlquilerVenta = alquiler_venta.objects.get(id=id)
    AlquilerVenta.delete()

    return redirect('/ven')


# ------------------Deudas-----------------------

def homeDeudas(request):
    deudas = deuda.objects.all()
    alquileres_deuda = alquiler_deuda.objects.all()
    return render(request, "deudas.html", {"deudas": deudas, "alquileres_deuda": alquileres_deuda})


def registrarDeuda(request):
    cliente = request.POST['txtCliente']
    producto = request.POST['txtProducto']
    cantidad = request.POST['txtCantidad']
    fecha = request.POST['txtFecha']

    Deuda = deuda.objects.create(cliente=cliente, producto=producto, cantidad=cantidad, fecha=fecha)

    return redirect('/deu')

def eliminarDeuda(request, id):
    Deuda = deuda.objects.get(id=id)
    cliente_obj = Deuda.cliente
    amount = Deuda.producto.precio * Deuda.cantidad

    # Create a venta record before deleting deuda
    venta.objects.create(
        cliente=cliente_obj,
        producto=Deuda.producto,
        cantidad=Deuda.cantidad,
        monto=Deuda.producto.precio * Deuda.cantidad,
        fecha=Deuda.fecha,
        tipo_pago=Deuda.tipo_pago
    )

    cliente_obj.deuda -= amount
    cliente_obj.save()
    Deuda.delete()

    return redirect('/deu')

def eliminarAlquilerDeuda(request, id):
    AlquilerDeuda = alquiler_deuda.objects.get(id=id)
    cliente_obj = AlquilerDeuda.cliente
    amount = AlquilerDeuda.precio * AlquilerDeuda.tiempo

    # Create a alquiler_venta record before deleting alquiler_deuda
    alquiler_venta.objects.create(
        cliente=cliente_obj,
        turno=AlquilerDeuda.turno,
        tiempo=AlquilerDeuda.tiempo,
        precio=AlquilerDeuda.precio,
        monto=AlquilerDeuda.precio * AlquilerDeuda.tiempo,
        fecha=AlquilerDeuda.fecha
    )

    cliente_obj.deuda -= amount
    cliente_obj.save()
    AlquilerDeuda.delete()

    return redirect('/deu')

def compras(request):
    clientes = cliente.objects.all()
    productos = producto.objects.all()
    return render(request, "compras.html", {"clientes": clientes, "productos": productos})

@csrf_exempt
def actualizar_tasa(request):
    if request.method == "POST":
        nueva_tasa = request.POST.get("tasa")
        from decimal import Decimal
        try:
            nueva_tasa = Decimal(nueva_tasa)
        except:
            nueva_tasa = Decimal('0.00')
        tasa_obj = tasa_cambio.objects.first()
        if not tasa_obj:
            tasa_obj = tasa_cambio.objects.create(tasa=nueva_tasa)
        else:
            tasa_obj.tasa = nueva_tasa
            tasa_obj.save()
        return redirect("/com/")
    return redirect("/com/")

# ------------------Reportes-----------------------

def homeReportes(request):
    today = date.today()
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)

    # Get date range from request
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')

    if start_date and end_date:
        try:
            start_date = date.fromisoformat(start_date)
            end_date = date.fromisoformat(end_date)
        except ValueError:
            start_date = month_ago
            end_date = today
    else:
        start_date = month_ago
        end_date = today

    # Ganancia diaria productos
    daily_profit_ventas = venta.objects.filter(fecha=today).aggregate(
        total=Sum((F('producto__precio') - F('producto__costo')) * F('cantidad'))
    )['total'] or 0

    # Ganancia diaria alquileres
    daily_profit_alquileres = alquiler_venta.objects.filter(fecha=today).aggregate(
        total=Sum(F('precio') * F('tiempo'))
    )['total'] or 0

    daily_profit = daily_profit_ventas + daily_profit_alquileres

    # Ganancia semanal productos
    weekly_profit_ventas = venta.objects.filter(fecha__gte=week_ago).aggregate(
        total=Sum((F('producto__precio') - F('producto__costo')) * F('cantidad'))
    )['total'] or 0

    # Ganancia semanal alquileres
    weekly_profit_alquileres = alquiler_venta.objects.filter(fecha__gte=week_ago).aggregate(
        total=Sum(F('precio') * F('tiempo'))
    )['total'] or 0

    weekly_profit = weekly_profit_ventas + weekly_profit_alquileres

    # Ganancia mensual productos
    monthly_profit_ventas = venta.objects.filter(fecha__gte=month_ago).aggregate(
        total=Sum((F('producto__precio') - F('producto__costo')) * F('cantidad'))
    )['total'] or 0

    # Ganancia mensual alquileres
    monthly_profit_alquileres = alquiler_venta.objects.filter(fecha__gte=month_ago).aggregate(
        total=Sum(F('precio') * F('tiempo'))
    )['total'] or 0

    monthly_profit = monthly_profit_ventas + monthly_profit_alquileres

    # Ganancia en el rango seleccionado
    range_profit_ventas = venta.objects.filter(fecha__gte=start_date, fecha__lte=end_date).aggregate(
        total=Sum((F('producto__precio') - F('producto__costo')) * F('cantidad'))
    )['total'] or 0

    range_profit_alquileres = alquiler_venta.objects.filter(fecha__gte=start_date, fecha__lte=end_date).aggregate(
        total=Sum(F('precio') * F('tiempo'))
    )['total'] or 0

    range_profit = range_profit_ventas + range_profit_alquileres

    # Deudas totales en el rango
    total_debts = deuda.objects.filter(fecha__gte=start_date, fecha__lte=end_date).aggregate(
        total=Sum(F('monto'))
    )['total'] or 0

    # Productos más vendidos en el rango
    best_selling = producto.objects.annotate(
        total_vendido=Sum('venta__cantidad', filter=Q(venta__fecha__gte=start_date, venta__fecha__lte=end_date))
    ).filter(total_vendido__gt=0).order_by('-total_vendido')[:10]

    # Datos para gráfica semanal (últimos 7 días)
    weekly_data = []
    labels = []
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        profit_ventas = venta.objects.filter(fecha=day).aggregate(
            total=Sum((F('producto__precio') - F('producto__costo')) * F('cantidad'))
        )['total'] or 0
        profit_alquileres = alquiler_venta.objects.filter(fecha=day).aggregate(
            total=Sum(F('precio') * F('tiempo'))
        )['total'] or 0
        profit = profit_ventas + profit_alquileres
        weekly_data.append(float(profit))
        labels.append(day.strftime('%d/%m'))

    # Serialize data for JS
    best_selling_list = list(best_selling.values('nombre', 'total_vendido'))

    context = {
        'daily_profit': daily_profit,
        'weekly_profit': weekly_profit,
        'monthly_profit': monthly_profit,
        'range_profit': range_profit,
        'total_debts': total_debts,
        'best_selling': best_selling,
        'weekly_labels': json.dumps(labels),
        'weekly_data': json.dumps(weekly_data),
        'best_selling_json': json.dumps(best_selling_list),
        'start_date': start_date.isoformat(),
        'end_date': end_date.isoformat(),
    }
    return render(request, "reportes.html", context)

# ------------------Movimientos-----------------------

def homeMovimientos(request):
    movimientos = movimiento.objects.all().order_by('-fecha')
    return render(request, "movimientos.html", {"movimientos": movimientos})



