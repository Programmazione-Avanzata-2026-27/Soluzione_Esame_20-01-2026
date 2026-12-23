from database.DB_connect import DBConnect
from model.artist import Artist
from model.connection import Connection

class DAO:

    @staticmethod
    def get_all_artists():

        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor(dictionary=True)
        query = """
                SELECT *
                FROM artist a
                """
        cursor.execute(query)
        for row in cursor:
            artist = Artist(id=row['id'], name=row['name'])
            result.append(artist)
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def get_artists_with_min_albums(min_albums, artists_dictionary):
        """Gli artisti con almeno min_albums album: sono i nodi del grafo"""
        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor(dictionary=True)
        query = """
                SELECT al.artist_id, COUNT(*) AS cnt
                FROM album al
                GROUP BY al.artist_id
                HAVING COUNT(*) >= %s
                """
        cursor.execute(query, (min_albums,))
        for row in cursor:
            artist = artists_dictionary[row['artist_id']]
            result.append(artist)
        cursor.close()
        conn.close()
        return result

    @staticmethod
    def get_edges(artists_dictionary):
        """Per ogni coppia di artisti, il numero di generi in comune (una riga per coppia)"""
        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor(dictionary=True)
        query = """
                SELECT al1.artist_id AS artist_id1, al2.artist_id AS artist_id2, COUNT(DISTINCT t1.genre_id) AS n_genres
                FROM album al1, track t1, album al2, track t2
                WHERE t1.album_id = al1.id
                AND t2.album_id = al2.id
                AND t1.genre_id = t2.genre_id
                AND al1.artist_id < al2.artist_id
                GROUP BY al1.artist_id, al2.artist_id
                """
        cursor.execute(query)
        for row in cursor:
            artist1 = artists_dictionary[row['artist_id1']]
            artist2 = artists_dictionary[row['artist_id2']]
            result.append(Connection(artist1, artist2, row['n_genres']))
        cursor.close()
        conn.close()
        return result

    # ---------------------------------------------------------------------------
    # VARIANTE PIU' VELOCE (facoltativa): query semplice + intersezione di insiemi in Python.
    # Per usarla: decommentare questo metodo e il build_graph alternativo in model/model.py,
    # e commentare get_edges e il build_graph attuale.
    # La query a quattro tabelle qui sopra produce oltre un milione di righe intermedie:
    # su un database lento puo' richiedere molto tempo, questa no.
    # ---------------------------------------------------------------------------
    # @staticmethod
    # def get_artist_genres(artists_dictionary):
    #     conn = DBConnect.get_connection()
    #     result = {}
    #     cursor = conn.cursor(dictionary=True)
    #     query = """
    #             SELECT DISTINCT al.artist_id, t.genre_id
    #             FROM album al, track t
    #             WHERE t.album_id = al.id
    #             AND t.genre_id IS NOT NULL
    #             """
    #     cursor.execute(query)
    #     for row in cursor:
    #         artist = artists_dictionary[row['artist_id']]
    #         if artist not in result:
    #             result[artist] = set()
    #         result[artist].add(row['genre_id'])
    #     cursor.close()
    #     conn.close()
    #     return result

    @staticmethod
    def get_artists_with_long_track(min_duration_in_ms, artists_dictionary):
        """Gli artisti con almeno una canzone di durata >= min_duration_in_ms"""
        conn = DBConnect.get_connection()
        result = []
        cursor = conn.cursor(dictionary=True)
        query = """
                SELECT DISTINCT al.artist_id
                FROM album al, track tr
                WHERE tr.album_id = al.id
                AND tr.milliseconds >= %s
                """
        cursor.execute(query, (min_duration_in_ms,))
        for row in cursor:
            artist = artists_dictionary[row['artist_id']]
            result.append(artist)
        cursor.close()
        conn.close()
        return result
