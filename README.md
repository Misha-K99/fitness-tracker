# Fitness Tracker

Persönliche Fitness-App fürs iPhone, im Apple-Stil. Läuft in Safari ab iOS 15, auch offline, und kommt als Icon auf den Home-Bildschirm.

## Funktionen

**Ernährung:** Kalorien- und Proteinringe · Essen per Foto über Claude · Favoriten · Mahlzeiten von gestern kopieren · „Was passt noch?“ · Rezepte mit Nährwerten · Wochenplan für Meal-Prep · Einkaufsliste · Kalorien nach Trainings- und Ruhetag

**Training:** Upper/Lower-Plan · Satz für Satz mit Double Progression · Pausentimer · Plateau-Erkennung mit Deload · Übung tauschen · Notizen · Wochenvolumen pro Muskelgruppe · Bestwerte

**Fortschritt:** Gewicht mit 7-Tage-Trend · wöchentliche Kalorienanpassung · Prognose zum Zielgewicht · Wochenrückblick · Streaks · Kraftdiagramme

## Auf GitHub veröffentlichen

1. Alle Dateien aus diesem Ordner in das Repository hochladen (**Add file → Upload files**). Sie müssen direkt im Hauptverzeichnis liegen, nicht in einem Unterordner. Danach auf **Commit changes** tippen.
2. **Settings → Pages**: bei „Source“ **Deploy from a branch**, dann Branch **main** und Ordner **/ (root)** wählen, **Save**.
3. Nach 1–2 Minuten läuft die App unter `https://<dein-name>.github.io/<repository>/`.
4. Auf dem iPhone den Link in **Safari** öffnen → **Teilen → Zum Home-Bildschirm**.

## Daten

Alle Daten liegen nur auf deinem iPhone. Im Profil unter **Backup sichern** legst du regelmäßig eine Sicherung an, z. B. in iCloud Drive. Mit **Backup laden** stellst du sie wieder her.

## Dateien

| Datei | Zweck |
|---|---|
| `index.html` | Die komplette App |
| `manifest.json` | Name und Icon für den Home-Bildschirm |
| `sw.js` | Offline-Speicher |
| `icon-*.png` | App-Icons |
| `.nojekyll` | Sorgt dafür, dass GitHub Pages die Dateien unverändert ausliefert |
