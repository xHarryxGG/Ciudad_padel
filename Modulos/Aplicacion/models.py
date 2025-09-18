from django.db import models
from django.db.models import F
from decimal import Decimal

# Modelo de Cliente
class cliente(models.Model):
    cedula = models.CharField(max_length=8, primary_key=True)
    nombre = models.CharField(max_length=40)
    direccion = models.CharField(max_length=40)
    deuda = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal('0.00'))

    def __str__(self):
        return f"{self.nombre} ({self.cedula})"

# Modelo de Producto
class producto(models.Model):
    codigo = models.CharField(max_length=8, primary_key=True)
    nombre = models.CharField(max_length=40)
    descripcion = models.CharField(max_length=100)
    costo = models.DecimalField(max_digits=10, decimal_places=2)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    cantidad = models.IntegerField(default=0)
    categoria = models.CharField(max_length=40)


    def __str__(self):
        return f"{self.nombre} ({self.codigo})"

# Modelo de Venta
class venta(models.Model):
    TIPO_PAGO_CHOICES = [
        ('Efectivo', 'Efectivo'),
        ('Punto', 'Punto'),
        ('Pago Móvil', 'Pago Móvil'),
        ('Divisas', 'Divisas'),
    ]
    id = models.AutoField(primary_key=True)
    cliente = models.ForeignKey(cliente, on_delete=models.CASCADE)
    producto = models.ForeignKey(producto, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)
    monto = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    fecha = models.DateField(auto_now_add=True)
    tipo_pago = models.CharField(max_length=20, choices=TIPO_PAGO_CHOICES, default='Divisas')

    def __str__(self):
        return f"Venta {self.id}: {self.cliente} - {self.producto} x{self.cantidad} ({self.fecha})"

# Modelo de Deuda
class deuda(models.Model):
    TIPO_PAGO_CHOICES = [
        ('Efectivo', 'Efectivo'),
        ('Punto', 'Punto'),
        ('Pago Móvil', 'Pago Móvil'),
        ('Divisas', 'Divisas'),
    ]
    id = models.AutoField(primary_key=True)
    cliente = models.ForeignKey(cliente, on_delete=models.CASCADE, related_name="deudas")
    producto = models.ForeignKey(producto, on_delete=models.CASCADE)
    cantidad = models.PositiveIntegerField(default=1)
    monto = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    fecha = models.DateField(auto_now_add=True)
    tipo_pago = models.CharField(max_length=20, choices=TIPO_PAGO_CHOICES, default='Divisas')

    def __str__(self):
        return f"Deuda {self.id}: {self.cliente} - {self.producto} x{self.cantidad} ({self.fecha})"

# Modelo de Alquiler
class alquiler(models.Model):
    id = models.AutoField(primary_key=True)
    cliente = models.ForeignKey(cliente, on_delete=models.CASCADE)
    turno = models.CharField(max_length=10)  # manana or tarde
    tiempo = models.DecimalField(max_digits=4, decimal_places=2)  # in hours
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    monto = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    fecha = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"Alquiler {self.id}: {self.cliente} - {self.turno} {self.tiempo}h ({self.fecha})"

# Modelo de Venta de Alquiler
class alquiler_venta(models.Model):
    id = models.AutoField(primary_key=True)
    cliente = models.ForeignKey(cliente, on_delete=models.CASCADE)
    turno = models.CharField(max_length=10)  # manana or tarde
    tiempo = models.DecimalField(max_digits=4, decimal_places=2)  # in hours
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    monto = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    fecha = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"Venta Alquiler {self.id}: {self.cliente} - {self.turno} {self.tiempo}h ({self.fecha})"

# Modelo de Deuda de Alquiler
class alquiler_deuda(models.Model):
    id = models.AutoField(primary_key=True)
    cliente = models.ForeignKey(cliente, on_delete=models.CASCADE, related_name="alquiler_deudas")
    turno = models.CharField(max_length=10)  # manana or tarde
    tiempo = models.DecimalField(max_digits=4, decimal_places=2)  # in hours
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    monto = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    fecha = models.DateField(auto_now_add=True)

    def __str__(self):
        return f"Deuda Alquiler {self.id}: {self.cliente} - {self.turno} {self.tiempo}h ({self.fecha})"

# Modelo de Tasa de Cambio
class tasa_cambio(models.Model):
    id = models.AutoField(primary_key=True)
    tasa = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    fecha_actualizacion = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Tasa: {self.tasa} VES/USD ({self.fecha_actualizacion})"

# Modelo de Movimiento
class movimiento(models.Model):
    ACCION_CHOICES = [
        ('Crear', 'Crear'),
        ('Editar', 'Editar'),
        ('Eliminar', 'Eliminar'),
    ]
    id = models.AutoField(primary_key=True)
    modelo = models.CharField(max_length=50)  # e.g., 'venta', 'deuda', 'producto'
    objeto_id = models.PositiveIntegerField()
    accion = models.CharField(max_length=20, choices=ACCION_CHOICES)
    descripcion = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.accion} {self.modelo} {self.objeto_id} ({self.fecha})"
