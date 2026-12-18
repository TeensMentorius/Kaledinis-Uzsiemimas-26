"""
laiko_juosta.py - paruošti komponentai (mokiniams šio failo keisti NEREIKIA).

Čia yra trys Flet komponentai:
    MetuIvykis  - vienas įvykis (kvadratėlis su ikona; paspaudus atsidaro langas)
    Sniegas     - krintančios snaigės (iš SVG failų aplanke "snaiges")
    LaikoJuosta - vertikali, slenkama (pelės ratuku) visų metų laiko juosta
                  kalėdiniu stiliumi, kurios fone sninga

Reikalinga Flet 1.x versija (pip install flet).
"""

import asyncio
import calendar
import random
import sys
from datetime import date
from pathlib import Path

import flet as ft

# --- Kalėdinės spalvos -------------------------------------------------------
EGLES_ZALIA = "#0B3D2E"      # puslapio fonas
ZALIA = "#146B3A"
RAUDONA = "#B3001B"
AUKSINE = "#E8B923"
KREMINE = "#FFF8E7"
SNIEGAS = "#FFFFFF"

# --- Išmatavimai -------------------------------------------------------------
DIENOS_AUKSTIS = 7       # kiek pikselių (vertikaliai) užima viena diena
VIRSUS = 30              # tuščias tarpas juostos viršuje ir apačioje
MENESIO_PLOTIS = 120     # mėnesio juostelės plotis kairėje
ASIS_X = 20 + MENESIO_PLOTIS + 40   # kur stovi pagrindinė (vertikali) linija
KVADRATO_DYDIS = 46      # įvykio kvadratėlio dydis
STULPELIO_PLOTIS = 60    # vieno "stulpelio" plotis, kai įvykiai persidengia
TARPAS = 6               # mažiausias tarpas tarp kvadratėlių
SNAIGIU_KIEKIS = 30      # kiek snaigių vienu metu krenta

MENESIAI = ["Sausis", "Vasaris", "Kovas", "Balandis", "Gegužė", "Birželis",
            "Liepa", "Rugpjūtis", "Rugsėjis", "Spalis", "Lapkritis", "Gruodis"]
MENESIAI_KILM = ["sausio", "vasario", "kovo", "balandžio", "gegužės", "birželio",
                 "liepos", "rugpjūčio", "rugsėjo", "spalio", "lapkričio", "gruodžio"]


def _gauti_data(reiksme):
    """Paverčia tekstą "2026-09-01" į datos objektą (arba palieka date)."""
    if isinstance(reiksme, date):
        return reiksme
    try:
        return date.fromisoformat(str(reiksme).strip())
    except ValueError:
        raise ValueError(
            f'Neteisinga data "{reiksme}". Rašyk taip: "2026-09-01" (metai-mėnuo-diena).'
        ) from None


def grazi_data(d: date) -> str:
    """2026-09-01  ->  2026 m. rugsėjo 1 d."""
    return f"{d.year} m. {MENESIAI_KILM[d.month - 1]} {d.day} d."


# =============================================================================
#  KOMPONENTAS: MetuIvykis
# =============================================================================
class MetuIvykis(ft.Container):
    """
    Vienas metų įvykis.

    Pavyzdys:
        MetuIvykis(
            data="2026-12-24",
            ikona=ft.Icons.PARK,
            pavadinimas="Kūčios",
            aprasas="Šventinė vakarienė su šeima.",
            spalva=ft.Colors.GREEN,     # nebūtina (numatyta - kalėdinė raudona)
        )
    """

    def __init__(self, data, ikona, pavadinimas, aprasas="", spalva=RAUDONA):
        super().__init__()
        self.diena = _gauti_data(data)
        self.ikona = ikona
        self.pavadinimas = pavadinimas
        self.aprasas = aprasas
        self.spalva = spalva

        # Kaip atrodo kvadratėlis laiko juostoje (lyg dovanėlė su auksiniu kaspinu)
        self.width = KVADRATO_DYDIS
        self.height = KVADRATO_DYDIS
        self.bgcolor = spalva
        self.border_radius = 10
        self.border = ft.Border.all(3, AUKSINE)
        self.alignment = ft.Alignment.CENTER
        # GestureDetector parodo "rankytę" (cursor: pointer), kai pelė virš kortelės
        self.content = ft.GestureDetector(
            mouse_cursor=ft.MouseCursor.CLICK,
            content=ft.Container(
                ft.Icon(ikona, color=SNIEGAS, size=24),
                alignment=ft.Alignment.CENTER,
                expand=True,
            ),
        )
        self.tooltip = f"{pavadinimas} ({self.diena.isoformat()})"
        self.shadow = ft.BoxShadow(blur_radius=10, spread_radius=1,
                                   color=ft.Colors.with_opacity(0.5, AUKSINE))
        self.ink = True
        self.on_click = self._parodyti_langa

    def _parodyti_langa(self, e):
        """Paspaudus ant kvadratėlio parodomas langas su įvykio pristatymu."""
        langas = ft.AlertDialog(
            bgcolor=KREMINE,
            shape=ft.RoundedRectangleBorder(radius=18),
            title=ft.Row(
                [
                    ft.Container(
                        ft.Icon(self.ikona, color=SNIEGAS, size=32),
                        width=60, height=60, bgcolor=self.spalva,
                        border=ft.Border.all(3, AUKSINE),
                        border_radius=12, alignment=ft.Alignment.CENTER,
                    ),
                    ft.Column(
                        [
                            ft.Text(self.pavadinimas, size=22,
                                    weight=ft.FontWeight.BOLD, color=RAUDONA),
                            ft.Text(grazi_data(self.diena), size=14, color=ZALIA,
                                    weight=ft.FontWeight.W_500),
                        ],
                        spacing=2, expand=True,
                    ),
                ],
                spacing=14,
            ),
            content=ft.Container(
                ft.Text(self.aprasas or "(aprašymo nėra)", size=16,
                        color=ft.Colors.BLACK_87),
                width=420,
            ),
            actions=[
                ft.FilledButton(
                    "Uždaryti",
                    icon=ft.Icons.CLOSE,
                    bgcolor=ZALIA, color=SNIEGAS,
                    on_click=lambda e: self.page.pop_dialog(),
                )
            ],
        )
        self.page.show_dialog(langas)


# =============================================================================
#  KOMPONENTAS: Sniegas
# =============================================================================
def _rasti_snaiges(aplankas):
    """Suranda visus .svg (ir .png) failus snaigių aplanke."""
    if not aplankas:
        return []
    kelias = Path(aplankas)
    if not kelias.is_absolute():
        # ieškome šalia paleidžiamo failo (main.py), o ne ten, iš kur paleista
        kelias = Path(sys.argv[0]).resolve().parent / kelias
    if not kelias.is_dir():
        print(f'[Sniegas] Aplanko "{kelias}" nėra - snigs paprastomis snaigėmis.')
        return []
    failai = sorted(list(kelias.glob("*.svg")) + list(kelias.glob("*.png")))
    if not failai:
        print(f'[Sniegas] Aplanke "{kelias}" nėra .svg failų - snigs paprastomis snaigėmis.')
    return [f.read_bytes() for f in failai]


class Sniegas(ft.Stack):
    """
    Krintančių snaigių sluoksnis. Snaigės imamos iš SVG failų aplanke
    (pvz. sugeneruotų https://supersnowflakemaker.com). Jei failų nėra,
    krenta paprastos snaigės ikonos.

    spalva - kokia spalva nudažyti snaiges (None - palikti originalias spalvas).
    """

    def __init__(self, aplankas="snaiges", kiekis=SNAIGIU_KIEKIS, spalva=SNIEGAS):
        super().__init__()
        self.paveiksleliai = _rasti_snaiges(aplankas)
        self.spalva = spalva
        self.plotis = 0
        self.aukstis = 0
        self._sninga = False
        self._rnd = random.Random()
        self.clip_behavior = ft.ClipBehavior.HARD_EDGE
        self.controls = [self._sukurti_snaige() for _ in range(kiekis)]

    def _sukurti_snaige(self):
        dydis = self._rnd.randint(18, 44)
        if self.paveiksleliai:
            vaizdas = ft.Image(
                src=self._rnd.choice(self.paveiksleliai),
                width=dydis, height=dydis, fit=ft.BoxFit.CONTAIN,
                color=self.spalva,
                color_blend_mode=ft.BlendMode.SRC_IN if self.spalva else None,
            )
        else:
            vaizdas = ft.Icon(ft.Icons.AC_UNIT, size=dydis, color=self.spalva or SNIEGAS)
        return ft.Container(
            vaizdas, width=dydis, height=dydis, left=-200, top=-200,
            opacity=round(self._rnd.uniform(0.35, 0.9), 2),
            rotate=ft.Rotate(0),
            # Animacija turi būti įjungta iš karto - kitaip Flet pirmo judesio neanimuoja
            animate_position=ft.Animation(1),
            animate_rotation=ft.Animation(1),
        )

    def nustatyti_dydi(self, plotis, aukstis):
        self.plotis, self.aukstis = plotis, aukstis

    def pradeti(self, page):
        """Paleidžia snigimą (kiekviena snaigė krenta savo tempu)."""
        if self._sninga:
            return
        self._sninga = True
        if self.aukstis <= 0 and page.width and page.height:
            # kol dar nežinome tikslaus dydžio - apytikslis spėjimas
            self.nustatyti_dydi(page.width - 40, page.height - 150)
        for snaige in self.controls:
            page.run_task(self._kristi, snaige)

    def sustabdyti(self):
        self._sninga = False

    async def _kristi(self, s):
        rnd = self._rnd
        pirmas_kartas = True
        try:
            while self._sninga:
                if self.aukstis <= 0 or self.plotis <= 0:
                    await asyncio.sleep(0.3)
                    continue
                # 1) akimirksniu (per 1 ms) perkeliame snaigę į viršų (pirmą kartą - bet kur)
                pradzia = (rnd.uniform(-s.height, self.aukstis) if pirmas_kartas
                           else -s.height - rnd.uniform(5, 120))
                pirmas_kartas = False
                s.animate_position = ft.Animation(1)
                s.animate_rotation = ft.Animation(1)
                s.left = rnd.uniform(0, max(1, self.plotis - s.width))
                s.top = pradzia
                s.update()
                await asyncio.sleep(0.1)

                # 2) su animacija leidžiame jai nukristi žemyn
                greitis = rnd.uniform(35, 90)                 # pikseliai per sekundę
                trukme = (self.aukstis + 5 - pradzia) / greitis
                animacija = ft.Animation(int(trukme * 1000), ft.AnimationCurve.LINEAR)
                s.animate_position = animacija
                s.animate_rotation = animacija
                s.top = self.aukstis + 5
                s.left = s.left + rnd.uniform(-80, 80)        # vėjas truputį neša į šoną
                s.rotate = ft.Rotate(s.rotate.angle + rnd.uniform(-4, 4))
                s.update()
                await asyncio.sleep(trukme)
        except Exception:
            # langas uždarytas arba komponentas pašalintas - tiesiog nustojame snigti
            self._sninga = False


# =============================================================================
#  KOMPONENTAS: LaikoJuosta
# =============================================================================
class LaikoJuosta(ft.Container):
    """
    Vertikali visų metų laiko juosta. Įvykiai patys atsiduria savo vietoje.
    Slenkama pelės ratuku (arba tempiant slankiklį dešinėje).
    Fone krenta snaigės iš aplanko `snaiges`.

    Pavyzdys:
        LaikoJuosta(metai=2026, ivykiai=[MetuIvykis(...), MetuIvykis(...)],
                    snaiges="snaiges")
    """

    def __init__(self, metai, ivykiai=None, snaiges="snaiges",
                 snaigiu_kiekis=SNAIGIU_KIEKIS, snaigiu_spalva=SNIEGAS):
        super().__init__()
        self.metai = metai
        self.ivykiai = list(ivykiai or [])

        for iv in self.ivykiai:
            if not isinstance(iv, MetuIvykis):
                raise TypeError("Į laiko juostą galima dėti tik MetuIvykis(...) komponentus.")
            if iv.diena.year != metai:
                raise ValueError(
                    f'Įvykio "{iv.pavadinimas}" data {iv.diena} nėra {metai} metais.'
                )

        # Juosta užima visą likusią lango vietą, o jos turinys slenkamas.
        self.expand = True
        self.bgcolor = ft.Colors.with_opacity(0.25, ft.Colors.BLACK)
        self.border_radius = 16
        self.border = ft.Border.all(2, AUKSINE)
        self.clip_behavior = ft.ClipBehavior.ANTI_ALIAS

        # Du sluoksniai: apačioje krentantis sniegas, viršuje slenkama juosta.
        self.sniegas = Sniegas(snaiges, snaigiu_kiekis, snaigiu_spalva)
        self.sniegas.left = self.sniegas.top = self.sniegas.right = self.sniegas.bottom = 0
        slenkama = ft.Column(
            [ft.Row([self._sukurti_juosta()], alignment=ft.MainAxisAlignment.CENTER)],
            scroll=ft.ScrollMode.ALWAYS,
            left=10, top=10, right=10, bottom=10,
        )
        self.content = ft.Stack([self.sniegas, slenkama], expand=True)
        self.on_size_change = self._pasikeite_dydis

    def _pasikeite_dydis(self, e):
        self.sniegas.nustatyti_dydi(e.width - 4, e.height - 4)

    def did_mount(self):
        super().did_mount()
        self.sniegas.pradeti(self.page)

    def will_unmount(self):
        self.sniegas.sustabdyti()
        super().will_unmount()

    # --- pagalbinės funkcijos ---
    def _y(self, d: date) -> float:
        """Kur (pikseliais nuo viršaus) yra dienos vidurys."""
        diena_metuose = d.timetuple().tm_yday  # 1 ... 365/366
        return VIRSUS + (diena_metuose - 1) * DIENOS_AUKSTIS + DIENOS_AUKSTIS / 2

    def _paskirstyti_stulpeliais(self):
        """Persidengiančius įvykius sudeda vieną šalia kito."""
        stulpeliu_galai = []       # kur baigiasi paskutinis kvadratėlis kiekviename stulpelyje
        paskirstymas = []
        for iv in sorted(self.ivykiai, key=lambda i: i.diena):
            virsus = self._y(iv.diena) - KVADRATO_DYDIS / 2
            for nr, galas in enumerate(stulpeliu_galai):
                if virsus >= galas + TARPAS:
                    break
            else:
                nr = len(stulpeliu_galai)
                stulpeliu_galai.append(0)
            stulpeliu_galai[nr] = virsus + KVADRATO_DYDIS
            paskirstymas.append((iv, nr))
        return paskirstymas, max(1, len(stulpeliu_galai))

    # --- pati juosta ---
    def _sukurti_juosta(self) -> ft.Stack:
        dienu_sk = 366 if calendar.isleap(self.metai) else 365
        aukstis = VIRSUS * 2 + dienu_sk * DIENOS_AUKSTIS

        paskirstymas, stulpeliu_sk = self._paskirstyti_stulpeliais()
        ivykiu_x = ASIS_X + 34
        plotis = max(ivykiu_x + stulpeliu_sk * STULPELIO_PLOTIS + 20, 520)

        elementai = []

        # Mėnesių juostelės (pakaitomis raudona / žalia, su auksiniu kraštu)
        for men in range(1, 13):
            pradzia = self._y(date(self.metai, men, 1)) - DIENOS_AUKSTIS / 2
            dienu = calendar.monthrange(self.metai, men)[1]
            ziema = men in (12, 1, 2)
            elementai.append(ft.Container(
                ft.Column(
                    [
                        ft.Icon(ft.Icons.AC_UNIT if ziema else ft.Icons.STAR,
                                color=AUKSINE, size=18),
                        ft.Text(MENESIAI[men - 1], size=16,
                                weight=ft.FontWeight.BOLD, color=SNIEGAS),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=4,
                ),
                left=20, top=pradzia,
                width=MENESIO_PLOTIS, height=dienu * DIENOS_AUKSTIS,
                bgcolor=RAUDONA if men % 2 else ZALIA,
                border=ft.Border.only(top=ft.BorderSide(3, AUKSINE)),
                border_radius=ft.BorderRadius.only(top_left=10, bottom_left=10),
            ))

        # Dienų brūkšneliai ir kas 5-tos dienos numeris
        for nr in range(dienu_sk):
            d = date.fromordinal(date(self.metai, 1, 1).toordinal() + nr)
            ilgas = d.day == 1
            ilgis = 14 if ilgas else 6
            elementai.append(ft.Container(
                left=ASIS_X - ilgis, top=self._y(d) - 0.5,
                width=ilgis, height=2 if ilgas else 1,
                bgcolor=ft.Colors.with_opacity(0.7, SNIEGAS),
            ))
            if d.day % 5 == 0:
                elementai.append(ft.Container(
                    ft.Text(str(d.day), size=9, color=ft.Colors.with_opacity(0.8, SNIEGAS)),
                    left=ASIS_X - 34, top=self._y(d) - 7, width=22, height=14,
                    alignment=ft.Alignment.CENTER_RIGHT,
                ))

        # Pagrindinė linija - auksinė girlianda
        elementai.append(ft.Container(left=ASIS_X - 2, top=VIRSUS,
                                      width=4, height=dienu_sk * DIENOS_AUKSTIS,
                                      bgcolor=AUKSINE, border_radius=2))

        # "Šiandien" žymė (jei rodomi šie metai)
        siandien = date.today()
        if siandien.year == self.metai:
            y = self._y(siandien)
            elementai.append(ft.Container(left=20, top=y - 1, width=plotis - 40,
                                          height=2, bgcolor=SNIEGAS))
            elementai.append(ft.Container(
                ft.Row([ft.Icon(ft.Icons.STAR, size=12, color=RAUDONA),
                        ft.Text("Šiandien", size=11, color=RAUDONA,
                                weight=ft.FontWeight.BOLD)],
                       spacing=2, tight=True),
                left=plotis - 110, top=y - 10, height=20,
                padding=ft.Padding.symmetric(horizontal=8),
                bgcolor=SNIEGAS, border_radius=10,
            ))

        # Įvykiai: jungiamoji linija + auksinis "žaisliukas" ant ašies + kvadratėlis
        for iv, stulpelis in paskirstymas:
            y = self._y(iv.diena)
            kaire = ivykiu_x + stulpelis * STULPELIO_PLOTIS
            elementai.append(ft.Container(left=ASIS_X, top=y - 1,
                                          width=kaire - ASIS_X, height=2,
                                          bgcolor=AUKSINE))
            elementai.append(ft.Container(left=ASIS_X - 7, top=y - 7, width=14, height=14,
                                          bgcolor=iv.spalva, shape=ft.BoxShape.CIRCLE,
                                          border=ft.Border.all(2, AUKSINE)))
        for iv, stulpelis in paskirstymas:          # kvadratėliai - virš visų linijų
            iv.left = ivykiu_x + stulpelis * STULPELIO_PLOTIS
            iv.top = self._y(iv.diena) - KVADRATO_DYDIS / 2
            elementai.append(iv)

        return ft.Stack(elementai, width=plotis, height=aukstis)
