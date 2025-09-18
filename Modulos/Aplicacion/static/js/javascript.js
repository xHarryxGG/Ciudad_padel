let dataTable;
let dataTableInitialized = false;

const dataTableOptions = {
    pageLength: 4,
    destroy: true,
    language: {
        url: '//cdn.datatables.net/plug-ins/1.13.7/i18n/es-ES.json',
        lengthMenu: "Mostrar _MENU_ registros",
        info: "Mostrando de _START_ a _END_ de un total de _TOTAL_ registros",
        search: "Buscar:",
    }
};

const initDataTable = async () => {
    if (dataTableInitialized) {
        dataTable.destroy();
    }

    dataTable = $(".table").DataTable(dataTableOptions);

    dataTableInitialized = true;
}

document.querySelector('.profile-container').addEventListener('click', function () {
    var profileOption = document.querySelector('.profile-option');
    if (profileOption.classList.contains('expand')) {
        profileOption.classList.remove('expand');
        profileOption.style.display = 'none';
    } else {
        profileOption.classList.add('expand');
        profileOption.style.display = 'flex';
    }
});

document.addEventListener("DOMContentLoaded", async () => {
    if (window.location.pathname !== '/com/') {
        await initDataTable();
    }

    if (window.location.pathname === '/com/') {
        // Compras page JavaScript
        (function() {
            let carrito = {};
            let alquileres = [];
            let clienteSeleccionado = {cedula: '', nombre: ''};
            let tasaCambio = parseFloat(document.getElementById('tasa-cambio')?.getAttribute('data-tasa')) || 0;

            console.log('DOM cargado, inicializando event listeners para compras...');

            // Función para actualizar método de pago
            window.actualizarMetodo = function() {
                console.log('button clicked');
                const select = document.getElementById('tipo_pago_select');
                const display = document.getElementById('metodo-pago-display');
                if (select && display) {
                    const selectedText = select.options[select.selectedIndex].text;
                    display.textContent = 'Método de pago seleccionado: ' + selectedText;
                    alert('Método actualizado: ' + selectedText);
                } else {
                    alert('Error: select or display not found');
                }
            };

            // Agregar event listener al botón
            const btn = document.getElementById('btn-actualizar-metodo');
            console.log('button found:', btn);
            if (btn) {
                btn.addEventListener('click', actualizarMetodo);
                console.log('event listener added to button');
            }

            // Agregar event listener al select para actualizar automáticamente
            document.getElementById('tipo_pago_select')?.addEventListener('change', actualizarMetodo);

            // Print button
            document.getElementById('btn-imprimir')?.addEventListener('click', imprimirNota);

            // Filtro clientes
            document.getElementById('buscar-cliente')?.addEventListener('keyup', filtrarClientes);

            // Filtro productos
            document.getElementById('buscar-producto')?.addEventListener('keyup', filtrarProductos);

            // Botones de acción principales
            const botones = document.querySelectorAll('.btn-guardar-accion');
            console.log('Botones encontrados:', botones.length);
            botones.forEach(function(btn) {
                btn.addEventListener('click', guardarAccion);
            });

            // Cancelar compra
            document.getElementById('btn-cancelar-compra')?.addEventListener('click', cancelarCompra);

            // Delegación de eventos para elementos dinámicos
            delegarEventos();

            // Botón agregar cancha
            document.getElementById('btn-agregar-cancha')?.addEventListener('click', agregarCancha);

            // Auto-set price based on turno
            document.getElementById('turno')?.addEventListener('change', function() {
                const turno = this.value;
                const precioInput = document.getElementById('precio-cancha');
                if (turno === 'manana') {
                    precioInput.value = '10.00'; // Example price for morning
                } else if (turno === 'tarde') {
                    precioInput.value = '20.00'; // Example price for afternoon
                }
            });



            console.log('Event listeners inicializados para compras');

            function delegarEventos() {
                // Delegación para botones de selección de cliente
                document.addEventListener('click', function(e) {
                    if (e.target.classList.contains('btn-seleccionar-cliente')) {
                        e.preventDefault();
                        seleccionarCliente(e.target);
                    }
                });

                // Delegación para botones de agregar producto
                document.addEventListener('click', function(e) {
                    if (e.target.classList.contains('btn-agregar-producto')) {
                        e.preventDefault();
                        agregarProducto(e.target);
                    }
                });

                // Delegación para botones del carrito (creados dinámicamente)
                document.addEventListener('click', function(e) {
                    // Botones de cantidad
                    if (e.target.classList.contains('btn-cantidad')) {
                        e.preventDefault();
                        cambiarCantidad(e.target);
                    }

                    // Botones de quitar
                    if (e.target.classList.contains('btn-quitar')) {
                        e.preventDefault();
                        quitarProducto(e.target);
                    }

                    // Botones de quitar alquiler
                    if (e.target.classList.contains('btn-quitar-alquiler')) {
                        e.preventDefault();
                        quitarAlquiler(e.target);
                    }
                });
            }

            function filtrarClientes() {
                let filtro = this.value.toLowerCase();
                const filas = document.querySelectorAll('#tabla-clientes-simple tbody tr');
                filas.forEach(function(row) {
                    let nombre = row.children[1].textContent.toLowerCase();
                    let cedula = row.children[0].textContent.toLowerCase();
                    row.style.display = (nombre.includes(filtro) || cedula.includes(filtro)) ? '' : 'none';
                });
            }

            function filtrarProductos() {
                let filtro = this.value.toLowerCase();
                const filas = document.querySelectorAll('#tabla-productos-simple tbody tr');
                filas.forEach(function(row) {
                    let nombre = row.children[1].textContent.toLowerCase();
                    let codigo = row.children[0].textContent.toLowerCase();
                    row.style.display = (nombre.includes(filtro) || codigo.includes(filtro)) ? '' : 'none';
                });
            }

            function seleccionarCliente(btn) {
                console.log('Seleccionando cliente...');
                clienteSeleccionado.cedula = btn.getAttribute('data-cedula');
                clienteSeleccionado.nombre = btn.getAttribute('data-nombre');
                document.getElementById('cliente-cedula').textContent = clienteSeleccionado.cedula;
                document.getElementById('cliente-nombre').textContent = clienteSeleccionado.nombre;
                console.log('Cliente seleccionado:', clienteSeleccionado.nombre);
            }

            function agregarProducto(btn) {
                console.log('Agregando producto...');
                const codigo = btn.getAttribute('data-codigo');
                const nombre = btn.getAttribute('data-nombre');
                const precio = parseFloat(btn.getAttribute('data-precio').replace(',', '.')) || 0;

                if (carrito[codigo]) {
                    carrito[codigo].cantidad += 1;
                } else {
                    carrito[codigo] = { nombre, precio, cantidad: 1 };
                }
                actualizarCarrito();
                console.log('Producto agregado:', nombre);
            }

            function cambiarCantidad(btn) {
                const codigo = btn.getAttribute('data-codigo');
                const cambio = parseInt(btn.getAttribute('data-cambio'));

                if (carrito[codigo]) {
                    carrito[codigo].cantidad += cambio;
                    if (carrito[codigo].cantidad <= 0) {
                        delete carrito[codigo];
                    }
                    actualizarCarrito();
                }
            }

            function quitarProducto(btn) {
                const codigo = btn.getAttribute('data-codigo');
                delete carrito[codigo];
                actualizarCarrito();
            }

            function quitarAlquiler(btn) {
                const index = parseInt(btn.getAttribute('data-index'));
                alquileres.splice(index, 1);
                actualizarCarrito();
            }

            function agregarCancha() {
                console.log('Agregando alquiler de cancha...');
                const turno = document.getElementById('turno').value;
                const tiempo = parseFloat(document.getElementById('tiempo').value) || 0;
                const precio = parseFloat(document.getElementById('precio-cancha').value) || 0;

                if (!turno || tiempo <= 0 || precio <= 0) {
                    alert('Debe seleccionar turno, tiempo y precio válidos');
                    return;
                }

                const alquiler = { turno, tiempo, precio };
                alquileres.push(alquiler);
                actualizarCarrito();
                console.log('Alquiler agregado:', alquiler);
            }

            function actualizarCarrito() {
                let total = 0;
                const lista = document.getElementById('lista-productos');

                if (!lista) {
                    console.error('Elemento lista-productos no encontrado');
                    return;
                }

                lista.innerHTML = '';
                let hayProductos = false;

                for (const codigo in carrito) {
                    hayProductos = true;
                    const item = carrito[codigo];
                    const subtotal = item.precio * item.cantidad;
                    total += subtotal;

                    const div = document.createElement('div');
                    div.className = 'd-flex justify-content-between align-items-center mb-2';
                    div.innerHTML = `
                        <div>
                            <strong>${item.nombre}</strong> (Código: ${codigo})<br>
                            Precio: ${item.precio.toFixed(2)} USD | Cantidad: ${item.cantidad} | Subtotal: ${subtotal.toFixed(2)} USD
                        </div>
                        <div class="lista-productos-btn">
                            <button class="btn btn-sm btn-primary me-2 btn-cantidad" data-codigo="${codigo}" data-cambio="1">+</button>
                            <button class="btn btn-sm btn-secondary me-2 btn-cantidad" data-codigo="${codigo}" data-cambio="-1">-</button>
                            <button class="btn btn-sm btn-danger btn-quitar" data-codigo="${codigo}">Quitar</button>
                        </div>
                    `;
                    lista.appendChild(div);
                }

                // Agregar alquileres
                alquileres.forEach((alquiler, index) => {
                    hayProductos = true;
                    const subtotal = alquiler.precio * alquiler.tiempo;
                    total += subtotal;

                    const div = document.createElement('div');
                    div.className = 'd-flex justify-content-between align-items-center mb-2';
                    div.innerHTML = `
                        <div>
                            <strong>Alquiler de Cancha</strong> (Turno: ${alquiler.turno})<br>
                            Precio por hora: ${alquiler.precio.toFixed(2)} USD | Tiempo: ${alquiler.tiempo} h | Subtotal: ${subtotal.toFixed(2)} USD
                        </div>
                        <div class="lista-productos-btn">
                            <button class="btn btn-sm btn-danger btn-quitar-alquiler" data-index="${index}">Quitar</button>
                        </div>
                    `;
                    lista.appendChild(div);
                });

                if (!hayProductos) {
                    lista.innerHTML = 'Ningún producto seleccionado';
                }

                document.getElementById('total-usd').textContent = total.toFixed(2);
                document.getElementById('total-ves').textContent = (total * tasaCambio).toFixed(2);
            }

            function imprimirNota() {
                const cliente = document.getElementById('cliente-nombre').textContent;
                const productos = document.getElementById('lista-productos').innerHTML;
                const totalUSD = document.getElementById('total-usd').textContent;
                const totalVES = document.getElementById('total-ves').textContent;
                const tasa = document.getElementById('tasa-cambio').textContent;

                // Clean productos HTML to remove buttons
                const tempDiv = document.createElement('div');
                tempDiv.innerHTML = productos;
                const buttons = tempDiv.querySelectorAll('button');
                buttons.forEach(btn => btn.remove());
                const cleanProductos = tempDiv.innerHTML;

                const printWindow = window.open('', '', 'width=400,height=600');
                printWindow.document.write(`
                    <html>
                    <head>
                        <title>Nota de Entrega</title>
                        <style>
                            body {
                                font-family: 'Courier New', monospace;
                                font-size: 12px;
                                line-height: 1.2;
                                margin: 0;
                                padding: 10px;
                                width: 80mm;
                                max-width: 80mm;
                            }
                            h1 {
                                font-size: 16px;
                                text-align: center;
                                margin: 5px 0;
                                font-weight: bold;
                            }
                            h2 {
                                font-size: 14px;
                                text-align: center;
                                margin: 5px 0;
                            }
                            p {
                                margin: 5px 0;
                            }
                            .productos {
                                margin: 10px 0;
                            }
                            .producto {
                                margin: 5px 0;
                                padding: 5px 0;
                                border-bottom: 1px dashed #000;
                            }
                            .total {
                                font-weight: bold;
                                margin-top: 10px;
                            }
                        </style>
                    </head>
                    <body>
                        <h1>CIUDAD PADEL</h1>
                        <h2>Nota de Entrega</h2>
                        <p><strong>Cliente:</strong> ${cliente}</p>
                        <div class="productos">${cleanProductos}</div>
                        <p class="total"><strong>Total USD:</strong> ${totalUSD}</p>
                        <p class="total"><strong>Total VES:</strong> ${totalVES}</p>
                        <p><strong>Tasa:</strong> ${tasa} VES/USD</p>
                    </body>
                    </html>
                `);
                printWindow.document.close();
                printWindow.print();
            }

            function cancelarCompra() {
                if (confirm('¿Estás seguro de cancelar la compra?')) {
                    carrito = {};
                    clienteSeleccionado = {cedula: '', nombre: ''};
                    document.getElementById('cliente-cedula').textContent = 'Ninguno';
                    document.getElementById('cliente-nombre').textContent = 'Ninguno';
                    actualizarCarrito();
                }
            }

            function guardarAccion() {
                console.log('guardarAccion called');
                if (!clienteSeleccionado.cedula) {
                    alert('Debe seleccionar un cliente');
                    return;
                }
                if (Object.keys(carrito).length === 0 && alquileres.length === 0) {
                    alert('Debe seleccionar al menos un producto o un alquiler');
                    return;
                }

                const accion = this.getAttribute('data-accion');
                const registrarCompraUrl = document.getElementById('compras-data').getAttribute('data-registrar-compra-url');
                const form = document.createElement('form');
                form.method = 'POST';
                form.action = registrarCompraUrl;

                // Agregar CSRF token
                const csrfInput = document.createElement('input');
                csrfInput.type = 'hidden';
                csrfInput.name = 'csrfmiddlewaretoken';
                csrfInput.value = document.querySelector('[name=csrfmiddlewaretoken]')?.value || '';
                form.appendChild(csrfInput);

                // Agregar datos del cliente
                const clienteInput = document.createElement('input');
                clienteInput.type = 'hidden';
                clienteInput.name = 'cliente';
                clienteInput.value = clienteSeleccionado.cedula;
                form.appendChild(clienteInput);

                // Agregar acción
                const accionInput = document.createElement('input');
                accionInput.type = 'hidden';
                accionInput.name = 'accion';
                accionInput.value = accion;
                form.appendChild(accionInput);

                // Agregar productos
                for (const codigo in carrito) {
                    const input = document.createElement('input');
                    input.type = 'hidden';
                    input.name = `cantidad_${codigo}`;
                    input.value = carrito[codigo].cantidad;
                    form.appendChild(input);
                }

                // Agregar alquileres
                alquileres.forEach((alquiler, index) => {
                    const turnoInput = document.createElement('input');
                    turnoInput.type = 'hidden';
                    turnoInput.name = `alquiler_turno_${index}`;
                    turnoInput.value = alquiler.turno;
                    form.appendChild(turnoInput);

                    const tiempoInput = document.createElement('input');
                    tiempoInput.type = 'hidden';
                    tiempoInput.name = `alquiler_tiempo_${index}`;
                    tiempoInput.value = alquiler.tiempo;
                    form.appendChild(tiempoInput);

                    const precioInput = document.createElement('input');
                    precioInput.type = 'hidden';
                    precioInput.name = `alquiler_precio_${index}`;
                    precioInput.value = alquiler.precio;
                    form.appendChild(precioInput);
                });

                // Add tipo_pago to form
                const tipoPagoRadio = document.querySelector('input[name="tipo_pago"]:checked');
                if (tipoPagoRadio) {
                    console.log('Tipo de pago seleccionado:', tipoPagoRadio.value);
                    const tipoPagoInput = document.createElement('input');
                    tipoPagoInput.type = 'hidden';
                    tipoPagoInput.name = 'tipo_pago';
                    tipoPagoInput.value = tipoPagoRadio.value;
                    form.appendChild(tipoPagoInput);
                } else {
                    console.log('No se seleccionó tipo de pago');
                }

                document.body.appendChild(form);
                form.submit();
            }
        })();
    }
});



