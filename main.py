"""
=====================  UŽDUOTIS: MANO METŲ LAIKO JUOSTA  =====================

Programuoti beveik nieko nereikia - tereikia panaudoti paruoštus komponentus!

Kiekvienas įvykis aprašomas taip:

    MetuIvykis(
        data="2026-09-01",                 # data: "metai-mėnuo-diena"
        ikona=ft.Icons.SCHOOL,             # ikona kvadratėlyje
        pavadinimas="Mokslo metų pradžia", # trumpas pavadinimas
        aprasas="Grįžtame į mokyklą!",     # trumpas aprašas (rodomas lange)
        spalva=ft.Colors.GREEN,            # NEBŪTINA: kvadratėlio spalva
    ),

UŽDUOTYS:
  1. Paleisk programą ir paspausk ant esamų kvadratėlių.
  2. Įdėk bent 8 savo įvykius (gimtadienis, atostogos, šventės, varžybos...).
  3. Kiekvienam įvykiui parink tinkamą ikoną ir spalvą.
  4. Papildoma: pabandyk įdėti du įvykius tą pačią dieną - kas nutiks?
  5. SNAIGĖS: svetainėje https://supersnowflakemaker.com susikurk 3-5 savo
     snaiges, atsisiųsk jas kaip SVG ir įdėk į aplanką "assets/snaiges". Paleidus programą jos kris laiko juostos fone!

Juostą slink pelės ratuku aukštyn / žemyn.

Ikonų paieška:   https://flet.dev/docs/types/icons/
Ikonos pvz.:     ft.Icons.CAKE, ft.Icons.BEACH_ACCESS, ft.Icons.CELEBRATION,
                 ft.Icons.SPORTS_SOCCER, ft.Icons.MUSIC_NOTE, ft.Icons.FLIGHT,
                 ft.Icons.PARK, ft.Icons.AC_UNIT, ft.Icons.FAVORITE, ft.Icons.STAR
Spalvos pvz.:    ft.Colors.RED, ft.Colors.GREEN, ft.Colors.ORANGE,
                 ft.Colors.PURPLE, ft.Colors.PINK, ft.Colors.TEAL
===============================================================================
"""

import flet as ft

from laiko_juosta import AUKSINE, EGLES_ZALIA, LaikoJuosta, MetuIvykis

METAI = 2026
SNAIGIU_APLANKAS = "assets/snaiges"   # aplankas su tavo snaigių .svg failais

# ↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓  ČIA RAŠYK SAVO ĮVYKIUS  ↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓↓
IVYKIAI = [
    MetuIvykis(
        data="2026-01-01",
        ikona=ft.Icons.CELEBRATION,
        pavadinimas="Naujieji metai",
        aprasas="Metų pradžia - fejerverkai ir nauji pažadai sau.",
        spalva=ft.Colors.PURPLE,
    ),
    MetuIvykis(
        data="2026-09-01",
        ikona=ft.Icons.SCHOOL,
        pavadinimas="Mokslo metų pradžia",
        aprasas="Rugsėjo 1-oji - grįžtame į mokyklą!",
        spalva=ft.Colors.BLUE_700,
    ),
    MetuIvykis(
        data="2026-12-24",
        ikona=ft.Icons.PARK,
        pavadinimas="Kūčios",
        aprasas="Šventinė vakarienė su dvylika patiekalų ir visa šeima.",
        spalva=ft.Colors.GREEN_700,
    ),
    MetuIvykis(
        data="2026-12-25",
        ikona=ft.Icons.CARD_GIFTCARD,
        pavadinimas="Kalėdos",
        aprasas="Dovanos po eglute! Linksmų šv. Kalėdų!",
    ),

    # TODO: įdėk savo įvykius čia (nepamiršk kablelio po kiekvieno!)

]
# ↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑↑


def main(page: ft.Page):
    page.title = f"Mano {METAI} metai"
    page.bgcolor = EGLES_ZALIA
    page.padding = 20

    page.add(
        ft.Row(
            [
                ft.Icon(ft.Icons.PARK, color=AUKSINE, size=36),
                ft.Text(f"Mano {METAI}-ieji metai", size=30,
                        weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                ft.Icon(ft.Icons.PARK, color=AUKSINE, size=36),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        LaikoJuosta(metai=METAI, ivykiai=IVYKIAI, snaiges=SNAIGIU_APLANKAS),
    )


ft.run(main)
