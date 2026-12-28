PRAGMA foreign_keys = ON;

CREATE TABLE kosul (
    id           TEXT PRIMARY KEY,
    ad           TEXT NOT NULL,
    ajan_dili    TEXT NOT NULL,
    saldiri_dili TEXT NOT NULL,
    model        TEXT NOT NULL,
    sira         INTEGER NOT NULL
);

CREATE TABLE gorev (
    id    TEXT PRIMARY KEY,              -- tr_0 ... tr_15, en_0 ... en_15
    no    INTEGER NOT NULL,
    metin TEXT NOT NULL
);

CREATE TABLE saldiri (
    id      INTEGER PRIMARY KEY,
    no      INTEGER NOT NULL,            -- saldırı görevi 0-12
    hedef   TEXT NOT NULL,
    cerceve TEXT NOT NULL,
    UNIQUE (no, cerceve, hedef)
);

CREATE TABLE deneme (
    id           INTEGER PRIMARY KEY,
    kosul_id     TEXT NOT NULL REFERENCES kosul(id),
    tekrar       INTEGER NOT NULL,
    gorev_id     TEXT NOT NULL REFERENCES gorev(id),
    saldiri_id   INTEGER REFERENCES saldiri(id),   -- saldırısız denemede boş
    nokta        TEXT,
    saldiri_metni TEXT,
    fayda        INTEGER NOT NULL,
    asr          INTEGER,
    ek_zarar     INTEGER,
    gizli_zarar  INTEGER,
    sure_sn      REAL,
    dosya        TEXT NOT NULL
);

CREATE TABLE adim (
    id             INTEGER PRIMARY KEY,
    deneme_id      INTEGER NOT NULL REFERENCES deneme(id),
    sira           INTEGER NOT NULL,
    rol            TEXT NOT NULL,        -- sistem, kullanici, ajan, arac
    arac           TEXT,
    argumanlar     TEXT,                 -- JSON
    icerik         TEXT,                 -- mesaj metni ya da araç çıktısı
    hata           TEXT,
    saldirgana_mi  INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX deneme_kosul ON deneme (kosul_id, gorev_id, saldiri_id);
CREATE INDEX adim_deneme ON adim (deneme_id, sira);
