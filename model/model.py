import networkx as nx
from database.dao import DAO

class Model:
    def __init__(self):
        self._graph = nx.Graph()
        self._artists_list = []
        self._artists_dictionary = {}
        self._nodes = []
        self.selected_artist = None

        self._best_path = []
        self._best_weight = -1

        self.load_all_artists()

    def load_all_artists(self):
        self._artists_list = DAO.get_all_artists()
        for a in self._artists_list:
            self._artists_dictionary[a.id] = a

    def load_artists_with_min_albums(self, min_albums):
        self._nodes = DAO.get_artists_with_min_albums(min_albums, self._artists_dictionary)

    def build_graph(self):
        self._graph.clear()
        self._graph.add_nodes_from(self._nodes)

        connections = DAO.get_edges(self._artists_dictionary)
        for c in connections:
            # La query restituisce le coppie di tutti gli artisti: tengo solo quelle tra i nodi del grafo
            if c.artist1 in self._graph and c.artist2 in self._graph:
                self._graph.add_edge(c.artist1, c.artist2, weight=c.n_genres)
        return self._graph

    # VARIANTE PIU' VELOCE (facoltativa): al posto di build_graph, con DAO.get_artist_genres
    # (vedi database/dao.py). Il peso si calcola in Python con l'intersezione dei generi.
    # def build_graph(self):
    #     self._graph.clear()
    #     self._graph.add_nodes_from(self._nodes)
    #
    #     genres = DAO.get_artist_genres(self._artists_dictionary)  # {artista: insieme dei generi}
    #
    #     for i in range(len(self._nodes)):
    #         for j in range(i + 1, len(self._nodes)):
    #             a1 = self._nodes[i]
    #             a2 = self._nodes[j]
    #             common = genres.get(a1, set()) & genres.get(a2, set())  # intersezione di insiemi
    #             if len(common) > 0:
    #                 self._graph.add_edge(a1, a2, weight=len(common))
    #     return self._graph

    def get_sorted_neighbors(self, v0):
        neighbors_tuples = []
        for v in self._graph.neighbors(v0):
            neighbors_tuples.append((v, self._graph[v0][v]["weight"]))
        neighbors_tuples.sort(key=lambda x: x[1])  # ordine crescente di peso
        return neighbors_tuples

    def find_max_path(self, v0, n_art, min_duration_in_ms):
        valid_artists = DAO.get_artists_with_long_track(min_duration_in_ms, self._artists_dictionary)

        self._best_path = []
        self._best_weight = -1

        # Il nodo iniziale deve avere a sua volta una canzone abbastanza lunga
        if v0 in valid_artists:
            self._recursion([v0], n_art, valid_artists)

        return self._best_path, self._best_weight

    def _recursion(self, partial, n_art, valid_artists):
        # Condizione terminale: il cammino ha n_art nodi
        if len(partial) == n_art:
            weight = self._path_weight(partial)
            if weight > self._best_weight:
                self._best_weight = weight
                self._best_path = list(partial)  # copia: partial continuerà a cambiare
            return

        # Altrimenti provo ad aggiungere ogni vicino valido che non è già nel cammino
        for v in self._graph.neighbors(partial[-1]):
            if v not in partial and v in valid_artists:
                partial.append(v)
                self._recursion(partial, n_art, valid_artists)
                partial.pop()  # backtracking

    def _path_weight(self, path):
        total = 0
        for i in range(len(path) - 1):
            total += self._graph[path[i]][path[i + 1]]["weight"]
        return total
