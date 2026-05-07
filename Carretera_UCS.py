from arbol import Nodo


def buscar_solucion_UCS(conexiones, estado_inicial, solucion):

    nodos_visitados = []
    nodos_frontera = []

    nodo_inicial = Nodo(estado_inicial)
    nodo_inicial.set_costo(0)

    nodos_frontera.append(nodo_inicial)

    while len(nodos_frontera) != 0:

        nodos_frontera = sorted(
            nodos_frontera,
            key=lambda x: x.get_costo()
        )

        nodo = nodos_frontera.pop(0)
        nodos_visitados.append(nodo)

        if nodo.get_datos() == solucion:
            return nodo

        dato_nodo = nodo.get_datos()

        for ciudad_hija in conexiones[dato_nodo]:

            hijo = Nodo(ciudad_hija)
            hijo.set_padre(nodo)

            costo = conexiones[dato_nodo][ciudad_hija]
            hijo.set_costo(nodo.get_costo() + costo)

            if not hijo.en_lista(nodos_visitados):

                if hijo.en_lista(nodos_frontera):

                    for n in nodos_frontera:
                        if n.igual(hijo):
                            if hijo.get_costo() < n.get_costo():
                                nodos_frontera.remove(n)
                                nodos_frontera.append(hijo)
                else:
                    nodos_frontera.append(hijo)


if __name__ == "__main__":

    conexiones = {
        'Jiloyork': {'CDMX': 125, 'Queretaro': 513},
        'Morelos': {'Queretaro': 524},
        'CDMX': {'Jiloyork': 125, 'Queretaro': 433, 'Hidalgo': 491},
        'Hidalgo': {'CDMX': 491, 'Queretaro': 356, 'Mexicali': 309, 'Monterrey': 346},
        'Queretaro': {'San Luis Potosi': 203, 'Morelos': 514, 'Jiloyork': 513, 'CDMX': 423, 'Monterrey': 603, 'Sonora': 437, 'Hidalgo': 356, 'Mexicali': 313, 'Aguascalientes': 599},
        'San Luis Potosi': {'Aguascalientes': 390, 'Queretaro': 203},
        'Aguascalientes': {'Queretaro': 599, 'San Luis Potosi': 390},
        'Sonora': {'Queretaro': 437, 'Mexicali': 394},
        'Mexicali': {'Monterrey': 296, 'Queretaro': 313, 'Hidalgo': 309, 'Sonora': 394},
        'Monterrey': {'Mexicali': 296, 'Queretaro': 603, 'Hidalgo': 346}
    }

    estado_inicial = 'Jiloyork'
    solucion = 'Monterrey'

    nodo_solucion = buscar_solucion_UCS(
        conexiones,
        estado_inicial,
        solucion
    )

    resultado = []
    nodo = nodo_solucion

    while nodo.get_padre() != None:
        resultado.append(nodo.get_datos())
        nodo = nodo.get_padre()

    resultado.append(estado_inicial)
    resultado.reverse()

    print("Ruta:", resultado)
    print("Costo total:", nodo_solucion.get_costo())