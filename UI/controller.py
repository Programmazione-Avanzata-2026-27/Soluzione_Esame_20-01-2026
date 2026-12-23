import flet as ft
from UI.view import View
from model.model import Model

class Controller:
    def __init__(self, view: View, model: Model):
        self._view = view
        self._model = model

    def handle_create_graph(self, e):
        # n_alb: intero maggiore di 0
        try:
            n_alb = int(self._view.txtNumAlbumMin.value)
        except ValueError:
            self._view.show_alert("Inserire un numero intero per il numero minimo di album")
            return
        if n_alb <= 0:
            self._view.show_alert("Il numero minimo di album deve essere maggiore di 0")
            return

        self._model.load_artists_with_min_albums(n_alb)
        graph = self._model.build_graph()

        self._view.txt_result.controls.clear()
        self._view.txt_result.controls.append(
            ft.Text(f"Grafo creato: {graph.number_of_nodes()} nodi (artisti), {graph.number_of_edges()} archi")
        )

        # Riempio la casella a discesa (prima la svuoto, altrimenti ad ogni click si aggiungono duplicati)
        self._view.ddArtist.options.clear()
        self._view.ddArtist.value = None
        self._model.selected_artist = None
        for a in self._model._nodes:
            self._view.ddArtist.options.append(ft.dropdown.Option(text=a.name, key=a.id))

        # Abilito i controlli
        self._view.ddArtist.disabled = False
        self._view.btnArtistsConnected.disabled = False
        self._view.txtMaxArtists.disabled = False
        self._view.txtMinDuration.disabled = False
        self._view.btnSearchArtists.disabled = False

        self._view.update_page()

    def read_dropdown(self, e):
        id_artist = int(self._view.ddArtist.value)
        self._model.selected_artist = self._model._artists_dictionary[id_artist]

    def handle_connected_artists(self, e):
        u = self._model.selected_artist
        if u is None:
            self._view.show_alert("Selezionare un artista")
            return

        self._view.txt_result.controls.clear()
        self._view.txt_result.controls.append(ft.Text(f"Artisti collegati a {u.name}:"))
        i = 1
        for (v, weight) in self._model.get_sorted_neighbors(u):
            self._view.txt_result.controls.append(
                ft.Text(f"{i}) {v.name} - generi in comune: {weight}"))
            i += 1
        self._view.update_page()

    def handle_search_artists_path(self, e):
        u = self._model.selected_artist
        if u is None:
            self._view.show_alert("Selezionare un artista")
            return

        # n_art: intero tra 1 e il numero di artisti nella casella a discesa
        try:
            n_art = int(self._view.txtMaxArtists.value)
        except ValueError:
            self._view.show_alert("Inserire un numero intero per il numero di artisti")
            return
        if n_art < 1 or n_art > len(self._view.ddArtist.options):
            self._view.show_alert(f"Il numero di artisti deve essere compreso tra 1 e {len(self._view.ddArtist.options)}")
            return

        # d_min: numero frazionario maggiore di 0, in minuti
        try:
            d_min = float(self._view.txtMinDuration.value)
        except ValueError:
            self._view.show_alert("Inserire un numero per la durata minima (in minuti)")
            return
        if d_min <= 0:
            self._view.show_alert("La durata minima deve essere maggiore di 0")
            return

        d_min_ms = d_min * 60 * 1000  # i minuti diventano millisecondi, come nella tabella track

        path, weight = self._model.find_max_path(u, n_art, d_min_ms)

        self._view.txt_result.controls.clear()
        if len(path) == 0:
            self._view.show_alert("Nessun cammino trovato con questi parametri")
            self._view.update_page()
            return

        self._view.txt_result.controls.append(ft.Text(f"Cammino di peso massimo: {weight}"))
        i = 1
        for a in path:
            self._view.txt_result.controls.append(ft.Text(f"{i}) {a.name}"))
            i += 1
        self._view.update_page()
