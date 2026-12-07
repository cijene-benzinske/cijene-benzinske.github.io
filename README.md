# Cijene vode na benzinskim postajama

Stranica s cijenama negazirane i gazirane vode na postajama INA, Petrol i Tifon,
iz CSV cjenika koje lanci svaki dan objavljuju za svaku postaju.

- `obrada/fetch.py` – preuzme cjenike svih postaja sa stranica lanaca i izdvoji vode
- `obrada/build.py` – od toga slozi `site/cijene.json` (cijene u zonama, redoslijed postaja kao na karti)
- `obrada/osnova/` – popis voda i redoslijed postaja (karta ih povezuje po rednom broju)
- `site/` – sama stranica (cjenik, karta, razine cijena, po postaji); INA-inim cijenama
  stranica dodaje povratnu naknadu 0,10 EUR po boci jer je INA u cjeniku ne iskazuje
- `obrada/povijest.py` – svaki dan zapise cijene svake vode po postaji (`obrada/povijest/dani/`) i slozi
  `site/povijest.json`; stranica iz toga pokazuje kartice *Promjene cijena* i povijest u *Po postaji*
- `.github/workflows/povijest.yml` – svaki dan ujutro preuzme cjenike, dopise povijest i objavi stranicu
- `.github/workflows/tjedno.yml` – svakog ponedjeljka ujutro preuzme nove cijene i objavi stranicu;
  rucno: Actions → Tjedno azuriranje cijena → Run workflow
