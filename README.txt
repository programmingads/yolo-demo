====================================================
  LIVE AI OBJECT DETECTIE DEMO — INSTALLATIEHANDLEIDING
====================================================

Dit programma opent de webcam van de MacBook en herkent
automatisch objecten in beeld met behulp van AI (YOLO).


----------------------------------------------------
WAT HEB JE NODIG?
----------------------------------------------------

  - Een Mac met macOS
  - Internetverbinding (alleen bij de eerste keer opstarten)
  - Het programma "uv" moet geïnstalleerd zijn (zie stap 1)


----------------------------------------------------
STAP 1 — uv installeren (eenmalig)
----------------------------------------------------

Open de Terminal (zoek op "Terminal" via Spotlight of
in je Programma's → Hulpprogramma's).

Plak het volgende commando in de Terminal en druk op Enter:

    curl -LsSf https://astral.sh/uv/install.sh | sh

Sluit de Terminal daarna en open hem opnieuw.
Controleer of het gelukt is met:

    uv --version

Je ziet dan iets als: uv 0.9.x


----------------------------------------------------
STAP 2 — Naar de juiste map navigeren
----------------------------------------------------

Typ in de Terminal het volgende (pas het pad aan als de
map ergens anders staat):

Tip: je kunt de map vanuit Finder naar het Terminal-venster
slepen na het typen van "cd " (met spatie). Dan hoef je het
pad niet zelf in te typen.


----------------------------------------------------
STAP 3 — Demo starten
----------------------------------------------------

Typ dit commando en druk op Enter:

    ./run.sh

De eerste keer kan het LANG duren — soms wel 5 tot 10 minuten —
omdat alle benodigde bestanden automatisch worden gedownload
(dit is in totaal ongeveer 1 GB). Dit is normaal!

  !! Het lijkt alsof er niets gebeurt, maar de Terminal
     is gewoon aan het downloaden. Sluit hem NIET af.

Na de eerste keer is alles opgeslagen en start de demo
binnen een paar seconden op. Het downloaden hoeft dus
maar één keer te gebeuren.


----------------------------------------------------
DEMO STOPPEN
----------------------------------------------------

Klik op het cameravenster en druk op de toets  Q
om het programma netjes af te sluiten.

  !! Sluit het venster NIET via het rode kruisje,
     maar gebruik altijd de Q-toets.


----------------------------------------------------
VEELGESTELDE VRAGEN
----------------------------------------------------

V: De Mac vraagt om toestemming voor de camera.
A: Klik op "Sta toe" / "OK". Zonder cameratoegang
   werkt de demo niet.

V: Het scherm blijft zwart of er is geen beeld.
A: Controleer of een andere app (bijv. FaceTime of
   Teams) de camera al gebruikt. Sluit die app en
   probeer opnieuw.

V: De demo crasht / het venster verdwijnt.
A: Geen zorgen! Het programma herstart zichzelf
   automatisch binnen 2 seconden.

V: Ik zie de foutmelding "command not found: uv".
A: Sluit de Terminal, open hem opnieuw en probeer
   stap 1 opnieuw.

V: Kan ik de demo op een Windows-laptop draaien?
A: Nee, deze handleiding is alleen voor Mac.


----------------------------------------------------
SAMENVATTING (elke keer opnieuw starten)
----------------------------------------------------

  1. Open Terminal
  2. Sleep de map "yolo_demo" vanuit Finder naar het Terminal-venster
     (of typ: cd en dan het pad naar de map)
  3. Typ:  ./run.sh
  4. Druk op Q om te stoppen

====================================================
