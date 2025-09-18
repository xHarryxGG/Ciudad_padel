from django.urls import path
from . import views

urlpatterns = [
    #----------------compras-----------------
    path('registrar_compra/', views.registrar_compra, name='registrar_compra'),
    path('actualizar_tasa/', views.actualizar_tasa, name='actualizar_tasa'),
    path('', views.home),
    path('com/', views.homeCompras),
    path('cl/', views.homeClientes),
    path('registrarCliente/', views.registrarCliente, name='registrar_cliente'),
    path('edicionCliente/<cedula>', views.edicionCliente),
    path('editarCliente/', views.editarCliente),
    path('eliminarCliente/<cedula>', views.eliminarCliente),

    #----------------productos-----------------
    path('pro/', views.homeProductos),
    path('registrarProducto/', views.registrarProducto),
    path('edicionProducto/<codigo>', views.edicionProducto),
    path('editarProducto/', views.editarProducto),
    path('eliminarProducto/<codigo>', views.eliminarProducto),

    #----------------ventas-----------------
    path('ven/', views.homeVentas),
    path('registrarVenta/', views.registrarVenta),
    path('eliminarVenta/<id>', views.eliminarVenta),
    path('eliminarAlquilerVenta/<id>', views.eliminarAlquilerVenta),

    #----------------deudas-----------------
    path('deu/', views.homeDeudas),
    path('registrarDeuda/', views.registrarDeuda),
    path('eliminarDeuda/<id>', views.eliminarDeuda),
    path('eliminarAlquilerDeuda/<id>', views.eliminarAlquilerDeuda),

    #-------------------salir--------------------
    path("cerrar/", views.cerrar, name="cerrar"),

    #-------------------reportes--------------------
    path("rep/", views.homeReportes, name="reportes"),

    #-------------------movimientos--------------------
    path("mov/", views.homeMovimientos, name="movimientos"),
]