from django.db.models.signals import pre_save, post_save, post_delete
from django.dispatch import receiver
from .models import cliente, producto, venta, deuda, alquiler_venta, alquiler_deuda, movimiento

@receiver(post_save, sender=cliente)
def log_cliente_change(sender, instance, created, **kwargs):
    accion = 'Crear' if created else 'Editar'
    movimiento.objects.create(
        modelo='cliente',
        objeto_id=instance.cedula,
        accion=accion,
        descripcion=f"{accion} cliente: {instance.nombre} ({instance.cedula})"
    )

@receiver(post_delete, sender=cliente)
def log_cliente_delete(sender, instance, **kwargs):
    movimiento.objects.create(
        modelo='cliente',
        objeto_id=instance.cedula,
        accion='Eliminar',
        descripcion=f"Eliminar cliente: {instance.nombre} ({instance.cedula})"
    )

@receiver(pre_save, sender=producto)
def pre_log_producto_change(sender, instance, **kwargs):
    if instance.pk:
        try:
            old_instance = producto.objects.get(pk=instance.pk)
            instance._old_values = {
                'nombre': old_instance.nombre,
                'descripcion': old_instance.descripcion,
                'costo': old_instance.costo,
                'precio': old_instance.precio,
                'cantidad': old_instance.cantidad,
                'categoria': old_instance.categoria,
            }
        except producto.DoesNotExist:
            instance._old_values = None
    else:
        instance._old_values = None

@receiver(post_save, sender=producto)
def log_producto_change(sender, instance, created, **kwargs):
    if created:
        descripcion = f"Crear producto: {instance.nombre} ({instance.codigo})"
    else:
        old_values = getattr(instance, '_old_values', None)
        if old_values:
            changes = []
            for field in ['nombre', 'descripcion', 'costo', 'precio', 'cantidad', 'categoria']:
                old_val = old_values.get(field)
                new_val = getattr(instance, field)
                if old_val != new_val:
                    changes.append(f"{field}: {old_val} -> {new_val}")
            if changes:
                descripcion = f"Editar producto {instance.nombre} ({instance.codigo}): " + ", ".join(changes)
            else:
                descripcion = f"Editar producto: {instance.nombre} ({instance.codigo})"
        else:
            descripcion = f"Editar producto: {instance.nombre} ({instance.codigo})"
    movimiento.objects.create(
        modelo='producto',
        objeto_id=instance.codigo,
        accion='Crear' if created else 'Editar',
        descripcion=descripcion
    )

@receiver(post_delete, sender=producto)
def log_producto_delete(sender, instance, **kwargs):
    movimiento.objects.create(
        modelo='producto',
        objeto_id=instance.codigo,
        accion='Eliminar',
        descripcion=f"Eliminar producto: {instance.nombre} ({instance.codigo})"
    )

@receiver(post_save, sender=venta)
def log_venta_change(sender, instance, created, **kwargs):
    # Only log if not created by registrar_compra (manual edits only)
    if hasattr(instance, '_skip_log') and instance._skip_log:
        return
    accion = 'Crear' if created else 'Editar'
    movimiento.objects.create(
        modelo='venta',
        objeto_id=instance.id,
        accion=accion,
        descripcion=f"{accion} venta: {instance.producto.nombre} x{instance.cantidad} para {instance.cliente.nombre}"
    )

@receiver(post_delete, sender=venta)
def log_venta_delete(sender, instance, **kwargs):
    movimiento.objects.create(
        modelo='venta',
        objeto_id=instance.id,
        accion='Eliminar',
        descripcion=f"Eliminar venta: {instance.producto.nombre} x{instance.cantidad} para {instance.cliente.nombre}"
    )

@receiver(post_save, sender=deuda)
def log_deuda_change(sender, instance, created, **kwargs):
    # Only log if not created by registrar_compra (manual edits only)
    if hasattr(instance, '_skip_log') and instance._skip_log:
        return
    accion = 'Crear' if created else 'Editar'
    movimiento.objects.create(
        modelo='deuda',
        objeto_id=instance.id,
        accion=accion,
        descripcion=f"{accion} deuda: {instance.producto.nombre} x{instance.cantidad} para {instance.cliente.nombre}"
    )

@receiver(post_delete, sender=deuda)
def log_deuda_delete(sender, instance, **kwargs):
    movimiento.objects.create(
        modelo='deuda',
        objeto_id=instance.id,
        accion='Eliminar',
        descripcion=f"Eliminar deuda: {instance.producto.nombre} x{instance.cantidad} para {instance.cliente.nombre}"
    )

@receiver(post_save, sender=alquiler_venta)
def log_alquiler_venta_change(sender, instance, created, **kwargs):
    accion = 'Crear' if created else 'Editar'
    movimiento.objects.create(
        modelo='alquiler_venta',
        objeto_id=instance.id,
        accion=accion,
        descripcion=f"{accion} alquiler venta: {instance.turno} {instance.tiempo}h para {instance.cliente.nombre}"
    )

@receiver(post_delete, sender=alquiler_venta)
def log_alquiler_venta_delete(sender, instance, **kwargs):
    movimiento.objects.create(
        modelo='alquiler_venta',
        objeto_id=instance.id,
        accion='Eliminar',
        descripcion=f"Eliminar alquiler venta: {instance.turno} {instance.tiempo}h para {instance.cliente.nombre}"
    )

@receiver(post_save, sender=alquiler_deuda)
def log_alquiler_deuda_change(sender, instance, created, **kwargs):
    accion = 'Crear' if created else 'Editar'
    movimiento.objects.create(
        modelo='alquiler_deuda',
        objeto_id=instance.id,
        accion=accion,
        descripcion=f"{accion} alquiler deuda: {instance.turno} {instance.tiempo}h para {instance.cliente.nombre}"
    )

@receiver(post_delete, sender=alquiler_deuda)
def log_alquiler_deuda_delete(sender, instance, **kwargs):
    movimiento.objects.create(
        modelo='alquiler_deuda',
        objeto_id=instance.id,
        accion='Eliminar',
        descripcion=f"Eliminar alquiler deuda: {instance.turno} {instance.tiempo}h para {instance.cliente.nombre}"
    )
