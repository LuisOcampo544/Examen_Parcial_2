import json
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import render
from .arbol import Nodo

# ------------------------------------------------------------
# Grafos
# ------------------------------------------------------------
GRAFO_VUELOS = {
    'Jiloyork': ['Celaya', 'CDMX', 'Queretaro'],
    'Sonora': ['Zacatecas', 'Sinaloa'],
    'Guanajuato': ['Aguascalientes'],
    'Oaxaca': ['Queretaro', 'Tamaulipas'],
    'Sinaloa': ['Celaya', 'Sonora', 'Jiloyork'],
    'Queretaro': ['Monterrey'],
    'Celaya': ['Jiloyork', 'Sinaloa'],
    'Zacatecas': ['Sonora', 'Monterrey', 'Queretaro'],
    'Monterrey': ['Zacatecas', 'Sinaloa'],
    'Tamaulipas': ['Queretaro', 'CDMX', 'Aguascalientes', 'Guanajuato'],
    'CDMX': ['Tamaulipas', 'Zacatecas', 'Sinaloa', 'Jiloyork', 'Oaxaca'],
    'Aguascalientes': ['Guanajuato', 'Tamaulipas', 'Oaxaca', 'Zacatecas'],
}

GRAFO_CARRETERAS = {
    'Jiloyork': {'CDMX': 125, 'Queretaro': 513},
    'Morelos': {'Queretaro': 524},
    'CDMX': {'Jiloyork': 125, 'Queretaro': 433, 'Hidalgo': 491},
    'Hidalgo': {'CDMX': 491, 'Queretaro': 356, 'Mexicali': 309, 'Monterrey': 346},
    'Queretaro': {
        'San Luis Potosi': 203, 'Morelos': 514, 'Jiloyork': 513,
        'CDMX': 423, 'Monterrey': 603, 'Sonora': 437,
        'Hidalgo': 356, 'Mexicali': 313, 'Aguascalientes': 599
    },
    'San Luis Potosi': {'Aguascalientes': 390, 'Queretaro': 203},
    'Aguascalientes': {'Queretaro': 599, 'San Luis Potosi': 390},
    'Sonora': {'Queretaro': 437, 'Mexicali': 394},
    'Mexicali': {'Monterrey': 296, 'Queretaro': 313, 'Hidalgo': 309, 'Sonora': 394},
    'Monterrey': {'Mexicali': 296, 'Queretaro': 603, 'Hidalgo': 346}
}

# ------------------------------------------------------------
# Algoritmos de búsqueda
# ------------------------------------------------------------
def bfs(conexiones, inicio, solucion):
    """BFS devuelve (nodo_solucion, nodos_visitados)"""
    visitados = []
    frontera = []
    raiz = Nodo(inicio)
    frontera.append(raiz)

    while frontera:
        nodo = frontera.pop(0)
        visitados.append(nodo)

        if nodo.get_datos() == solucion:
            return nodo, len(visitados)

        dato = nodo.get_datos()
        hijos = []
        for ciudad in conexiones[dato]:
            hijo = Nodo(ciudad)
            hijo.set_padre(nodo)
            hijos.append(hijo)
            if not hijo.en_lista(visitados) and not hijo.en_lista(frontera):
                frontera.append(hijo)
        nodo.set_hijos(hijos)
    return None, len(visitados)


def dfs(conexiones, inicio, solucion):
    """DFS con pila (LIFO) devuelve (nodo_solucion, nodos_visitados)"""
    visitados = []
    frontera = []  # se usará como pila (pop() sin índice)
    raiz = Nodo(inicio)
    frontera.append(raiz)

    while frontera:
        nodo = frontera.pop()  # extrae el último → LIFO
        visitados.append(nodo)

        if nodo.get_datos() == solucion:
            return nodo, len(visitados)

        dato = nodo.get_datos()
        hijos = []
        # Recorremos en orden inverso para que al hacer pop() se exploren en el orden original
        for ciudad in reversed(conexiones[dato]):
            hijo = Nodo(ciudad)
            hijo.set_padre(nodo)
            hijos.append(hijo)
            if not hijo.en_lista(visitados) and not hijo.en_lista(frontera):
                frontera.append(hijo)
        nodo.set_hijos(hijos)
    return None, len(visitados)


def ucs(conexiones, inicio, solucion):
    """UCS devuelve (nodo_solucion, nodos_visitados)"""
    visitados = []
    frontera = []
    raiz = Nodo(inicio)
    raiz.set_costo(0)
    frontera.append(raiz)

    while frontera:
        frontera.sort(key=lambda x: x.get_costo())
        nodo = frontera.pop(0)
        visitados.append(nodo)

        if nodo.get_datos() == solucion:
            return nodo, len(visitados)

        dato = nodo.get_datos()
        for ciudad, costo in conexiones[dato].items():
            hijo = Nodo(ciudad)
            hijo.set_padre(nodo)
            hijo.set_costo(nodo.get_costo() + costo)

            if not hijo.en_lista(visitados):
                if hijo.en_lista(frontera):
                    for i, n in enumerate(frontera):
                        if n.igual(hijo) and hijo.get_costo() < n.get_costo():
                            frontera[i] = hijo
                            break
                else:
                    frontera.append(hijo)
    return None, len(visitados)


# ------------------------------------------------------------
# Vistas y endpoints
# ------------------------------------------------------------
def index(request):
    return render(request, 'index.html')


@csrf_exempt
def api_bfs(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Solo POST'}, status=405)
    data = json.loads(request.body)
    inicio = data.get('start')
    solucion = data.get('goal')

    nodo_sol, nodos_visitados = bfs(GRAFO_VUELOS, inicio, solucion)
    if not nodo_sol:
        return JsonResponse({'error': 'No se encontró solución'}, status=404)

    camino = []
    actual = nodo_sol
    while actual.get_padre() is not None:
        camino.append(actual.get_datos())
        actual = actual.get_padre()
    camino.append(inicio)
    camino.reverse()

    return JsonResponse({
        'path': camino,
        'nodos_visitados': nodos_visitados,
        'profundidad': len(camino) - 1
    })


@csrf_exempt
def api_dfs(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Solo POST'}, status=405)
    data = json.loads(request.body)
    inicio = data.get('start')
    solucion = data.get('goal')

    nodo_sol, nodos_visitados = dfs(GRAFO_VUELOS, inicio, solucion)
    if not nodo_sol:
        return JsonResponse({'error': 'No se encontró solución'}, status=404)

    camino = []
    actual = nodo_sol
    while actual.get_padre() is not None:
        camino.append(actual.get_datos())
        actual = actual.get_padre()
    camino.append(inicio)
    camino.reverse()

    return JsonResponse({
        'path': camino,
        'nodos_visitados': nodos_visitados,
        'profundidad': len(camino) - 1
    })


@csrf_exempt
def api_ucs(request):
    if request.method != 'POST':
        return JsonResponse({'error': 'Solo POST'}, status=405)
    data = json.loads(request.body)
    inicio = data.get('start')
    solucion = data.get('goal')

    nodo_sol, nodos_visitados = ucs(GRAFO_CARRETERAS, inicio, solucion)
    if not nodo_sol:
        return JsonResponse({'error': 'No se encontró solución'}, status=404)

    camino = []
    actual = nodo_sol
    while actual.get_padre() is not None:
        camino.append(actual.get_datos())
        actual = actual.get_padre()
    camino.append(inicio)
    camino.reverse()

    return JsonResponse({
        'path': camino,
        'nodos_visitados': nodos_visitados,
        'profundidad': len(camino) - 1,
        'costo_total': nodo_sol.get_costo()
    })