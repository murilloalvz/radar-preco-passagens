PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS rotas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    origem TEXT NOT NULL,
    destino TEXT NOT NULL,
    UNIQUE(origem, destino)
);

CREATE TABLE IF NOT EXISTS voos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    rota_id INTEGER NOT NULL,
    companhia TEXT NOT NULL,
    numero_voo TEXT NOT NULL,
    FOREIGN KEY (rota_id) REFERENCES rotas(id),
    UNIQUE(rota_id, companhia, numero_voo)
);

CREATE TABLE IF NOT EXISTS precos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    voo_id INTEGER NOT NULL,
    data TEXT NOT NULL,
    preco REAL NOT NULL,
    FOREIGN KEY (voo_id) REFERENCES voos(id),
    UNIQUE(voo_id, data)
);
