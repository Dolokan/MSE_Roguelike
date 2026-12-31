# MSE_Roguelike
Im Rahmen dieses Projekts wird ein 2D-Top-Down-Roguelike mit einem speziellen Fokus auf Techniken der modernen Softwareentwicklung umgesetzt.

Dabei handelt es sich um ein Computerspiel, bei dem Wellen an Gegnern die Spielfigur angreifen, während diese versucht den Gegnern auszuweichen und dabei automatisch Angriffe durchführt.

Mit jeder Welle kann der Spieler Upgrades für seine Waffen und Stats erwerben und so die immer schwierigeren Wellen meistern. Das Ziel ist es möglichst viele Wellen zu überleben. Jeder Spieldurchlauf ist dabei anders, z.B. durch zufällig platzierte Gegner und zufällige Upgrades im Shop.

## Voraussetzungen
* Python >= 3.12
* pip

## Ausführung
Das Programm ist unter Windows und Linux lauffähig. 

### Ausführung unter Linux

1. Virtual Environment anlegen:
```bash
python -m venv .venv
```
2. Virtual Environment aktivieren: 
```bash
source .venv/bin/activate
```
3. Abhängigkeiten installieren:
```bash
pip install -r requirements.txt
```
4. Spiel starten (ausgehend der Repository Root):
```bash
python -m src.main
```

### Ausführung unter Windows

1. Virtual Environment anlegen:
```bash
python -m venv .venv
```
2. Virtual Environment aktivieren: 
```bash
.venv\Scripts\Activate.ps1
```
3. Abhängigkeiten installieren
```bash
pip install -r requirements.txt
```
4. Spiel starten (ausgehend der Repository Root):
```bash
python -m src.main
```

## Verwendete Bibliotheken
* `pygame`: Quelloffene Bibliothek für die Entwicklung von 2D-Spielen und -Multimediaanwendungen.
* `pytest`: Testing-Framework zum Testen von Python-Anwendungen.

## Projektstruktur
```
.
├── font                        # Font-Assets
├── graphics                    # Grafik-Assets aus einer lizenzfreien Sprite-Bibliothek
│   ├── Animal
│   │   └── Chicken
│   ├── Backgrounds
│   ├── Character
│   │   └── NinjaGreen
│   │       └── SeparateAnim
│   ├── Items
│   │   └── Resource
│   └── Monster
│       ├── Slime
│       ├── Slime2
│       ├── Slime3
│       └── Slime4
└── src                         # Quellcode
    ├── application             # Enthält den übergreifenden Application-Service "GameSession"
    ├── combat                  # Bounded Context Combat
    │   ├── application
    │   │   ├── commands
    │   │   └── services
    │   ├── domain
    │   │   ├── events
    │   │   ├── model
    │   │   ├── services
    │   │   └── value_objects
    │   ├── exceptions
    │   └── infrastructure
    │       └── repositories
    ├── infrastructure          # Enthählt übergreifende Infrastruktur (Logger)
    ├── progression             # Bounded Context Progression
    │   ├── application
    │   │   ├── commands
    │   │   └── services
    │   ├── domain
    │   │   ├── events
    │   │   ├── model
    │   │   ├── services
    │   │   └── value_objects
    │   ├── exceptions
    │   └── infrastructure
    │       └── repositories
    ├── tests                   # Tests
    │   ├── application
    │   ├── combat
    │   │   ├── application
    │   │   ├── domain
    │   │   └── infrastructure
    │   ├── infrastructure
    │   ├── progression
    │   │   ├── application
    │   │   ├── domain
    │   │   └── infrastructure
    │   └── ui
    └── ui                      # Frontend
```