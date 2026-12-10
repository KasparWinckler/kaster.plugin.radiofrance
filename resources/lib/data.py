# SPDX-FileCopyrightText: 2026-present Kaspar Winckler
# SPDX-License-Identifier: GPL-3.0-or-later

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Station:
    title: str
    stream_url: str
    brand_id: str
    brand_name: str


@dataclass(frozen=True, slots=True)
class Brand:
    title: str
    stations: dict[str, Station]


BRANDS = {
    "fip": Brand(
        title="FIP",
        stations={
            "fip": Station(
                title="FIP",
                stream_url="https://stream.radiofrance.fr/fip/fip.m3u8",
                brand_id="fip",
                brand_name="fip",
            ),
            "fipcultes": Station(
                title="FIP Cultes",
                stream_url="https://stream.radiofrance.fr/fipcultes/fipcultes.m3u8",
                brand_id="fip",
                brand_name="fip_cultes",
            ),
            "fipelectro": Station(
                title="FIP Electro",
                stream_url="https://stream.radiofrance.fr/fipelectro/fipelectro.m3u8",
                brand_id="fip",
                brand_name="fip_electro",
            ),
            "fipgroove": Station(
                title="FIP Groove",
                stream_url="https://stream.radiofrance.fr/fipgroove/fipgroove.m3u8",
                brand_id="fip",
                brand_name="fip_groove",
            ),
            "fiphiphop": Station(
                title="FIP Hip-Hop",
                stream_url="https://stream.radiofrance.fr/fiphiphop/fiphiphop.m3u8",
                brand_id="fip",
                brand_name="fip_hiphop",
            ),
            "fipjazz": Station(
                title="FIP Jazz",
                stream_url="https://stream.radiofrance.fr/fipjazz/fipjazz.m3u8",
                brand_id="fip",
                brand_name="fip_jazz",
            ),
            "fipmetal": Station(
                title="FIP Metal",
                stream_url="https://stream.radiofrance.fr/fipmetal/fipmetal.m3u8",
                brand_id="fip",
                brand_name="fip_metal",
            ),
            "fipworld": Station(
                title="FIP Monde",
                stream_url="https://stream.radiofrance.fr/fipworld/fipworld.m3u8",
                brand_id="fip",
                brand_name="fip_world",
            ),
            "fipnouveautes": Station(
                title="FIP Nouveautés",
                stream_url="https://stream.radiofrance.fr/fipnouveautes/fipnouveautes.m3u8",
                brand_id="fip",
                brand_name="fip_nouveautes",
            ),
            "fippop": Station(
                title="FIP Pop",
                stream_url="https://stream.radiofrance.fr/fippop/fippop.m3u8",
                brand_id="fip",
                brand_name="fip_pop",
            ),
            "fipreggae": Station(
                title="FIP Reggae",
                stream_url="https://stream.radiofrance.fr/fipreggae/fipreggae.m3u8",
                brand_id="fip",
                brand_name="fip_reggae",
            ),
            "fiprock": Station(
                title="FIP Rock",
                stream_url="https://stream.radiofrance.fr/fiprock/fiprock.m3u8",
                brand_id="fip",
                brand_name="fip_rock",
            ),
            "fipsacrefrancais": Station(
                title="FIP Sacré français !",
                stream_url="https://stream.radiofrance.fr/fipsacrefrancais/fipsacrefrancais.m3u8",
                brand_id="fip",
                brand_name="fip_sacre_francais",
            ),
        },
    ),
    "franceculture": Brand(
        title="France Culture",
        stations={
            "franceculture": Station(
                title="France Culture",
                stream_url="https://stream.radiofrance.fr/franceculture/franceculture.m3u8",
                brand_id="franceculture",
                brand_name="franceculture",
            )
        },
    ),
    "franceinfo": Brand(
        title="franceinfo",
        stations={
            "franceinfo": Station(
                title="franceinfo",
                stream_url="https://stream.radiofrance.fr/franceinfo/franceinfo.m3u8",
                brand_id="franceinfo",
                brand_name="franceinfo",
            )
        },
    ),
    "franceinter": Brand(
        title="France Inter",
        stations={
            "franceinter": Station(
                title="France Inter",
                stream_url="https://stream.radiofrance.fr/franceinter/franceinter.m3u8",
                brand_id="franceinter",
                brand_name="franceinter",
            ),
            "franceinterlamusiqueinter": Station(
                title="France Inter La musique d'Inter",
                stream_url="https://stream.radiofrance.fr/franceinterlamusiqueinter/franceinterlamusiqueinter.m3u8",
                brand_id="franceinter",
                brand_name="franceinter_la_musique_inter",
            ),
        },
    ),
    "francemusique": Brand(
        title="France Musique",
        stations={
            "francemusique": Station(
                title="France Musique",
                stream_url="https://stream.radiofrance.fr/francemusique/francemusique.m3u8",
                brand_id="francemusique",
                brand_name="francemusique",
            ),
            "francemusiqueeasyclassique": Station(
                title="France Musique Classique Easy",
                stream_url="https://stream.radiofrance.fr/francemusiqueeasyclassique/francemusiqueeasyclassique.m3u8",
                brand_id="francemusique",
                brand_name="francemusique_classique_easy",
            ),
            "francemusiqueclassiquelove": Station(
                title="France Musique Classique Love",
                stream_url="https://stream.radiofrance.fr/francemusiqueclassiquelove/francemusiqueclassiquelove.m3u8",
                brand_id="francemusique",
                brand_name="francemusique_classique_love",
            ),
            "francemusiqueclassiqueplus": Station(
                title="France Musique Classique Plus",
                stream_url="https://stream.radiofrance.fr/francemusiqueclassiqueplus/francemusiqueclassiqueplus.m3u8",
                brand_id="francemusique",
                brand_name="francemusique_classique_plus",
            ),
            "francemusiqueconcertsradiofrance": Station(
                title="France Musique Concerts Radio France",
                stream_url="https://stream.radiofrance.fr/francemusiqueconcertsradiofrance/francemusiqueconcertsradiofrance.m3u8",
                brand_id="francemusique",
                brand_name="francemusique_concert_rf",
            ),
            "francemusiquebaroque": Station(
                title="France Musique La Baroque",
                stream_url="https://stream.radiofrance.fr/francemusiquebaroque/francemusiquebaroque.m3u8",
                brand_id="francemusique",
                brand_name="francemusique_baroque",
            ),
            "francemusiquelacontemporaine": Station(
                title="France Musique La Contemporaine",
                stream_url="https://stream.radiofrance.fr/francemusiquelacontemporaine/francemusiquelacontemporaine.m3u8",
                brand_id="francemusique",
                brand_name="francemusique_la_contemporaine",
            ),
            "francemusiquelajazz": Station(
                title="France Musique La Jazz",
                stream_url="https://stream.radiofrance.fr/francemusiquelajazz/francemusiquelajazz.m3u8",
                brand_id="francemusique",
                brand_name="francemusique_la_jazz",
            ),
            "francemusiquelabo": Station(
                title="France Musique Musique de Films",
                stream_url="https://stream.radiofrance.fr/francemusiquelabo/francemusiquelabo.m3u8",
                brand_id="francemusique",
                brand_name="francemusique_bo",
            ),
            "francemusiqueocoramonde": Station(
                title="France Musique Ocora Musiques du Monde",
                stream_url="https://stream.radiofrance.fr/francemusiqueocoramonde/francemusiqueocoramonde.m3u8",
                brand_id="francemusique",
                brand_name="francemusique_ocora_monde",
            ),
            "francemusiqueopera": Station(
                title="France Musique Opéra",
                stream_url="https://stream.radiofrance.fr/francemusiqueopera/francemusiqueopera.m3u8",
                brand_id="francemusique",
                brand_name="francemusique_opera",
            ),
            "francemusiquepianozen": Station(
                title="France Musique Piano Zen",
                stream_url="https://stream.radiofrance.fr/francemusiquepianozen/francemusiquepianozen.m3u8",
                brand_id="francemusique",
                brand_name="francemusique_piano_zen",
            ),
        },
    ),
    "francebleu": Brand(
        title="ICI",
        stations={
            "fb100pour100annees80": Station(
                title="ICI 100% années 80",
                stream_url="https://stream.radiofrance.fr/fb100pour100annees80/fb100pour100annees80.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_100pour100_annees80",
            ),
            "fbchansonfrancaise": Station(
                title="ICI 100% chanson française",
                stream_url="https://stream.radiofrance.fr/fbchansonfrancaise/fbchansonfrancaise.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_chanson_francaise",
            ),
            "fbalsace": Station(
                title="ICI Alsace",
                stream_url="https://stream.radiofrance.fr/fbalsace/fbalsace.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_alsace",
            ),
            "fbarmorique": Station(
                title="ICI Armorique",
                stream_url="https://stream.radiofrance.fr/fbarmorique/fbarmorique.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_armorique",
            ),
            "fbauxerre": Station(
                title="ICI Auxerre",
                stream_url="https://stream.radiofrance.fr/fbauxerre/fbauxerre.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_auxerre",
            ),
            "fbazur": Station(
                title="ICI Azur",
                stream_url="https://stream.radiofrance.fr/fbazur/fbazur.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_azur",
            ),
            "fbbearn": Station(
                title="ICI Béarn Bigorre",
                stream_url="https://stream.radiofrance.fr/fbbearn/fbbearn.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_bearn",
            ),
            "fbbelfort": Station(
                title="ICI Belfort-Montbéliard",
                stream_url="https://stream.radiofrance.fr/fbbelfort/fbbelfort.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_belfort_montbeliard",
            ),
            "fbberry": Station(
                title="ICI Berry",
                stream_url="https://stream.radiofrance.fr/fbberry/fbberry.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_berry",
            ),
            "fbbesancon": Station(
                title="ICI Besançon",
                stream_url="https://stream.radiofrance.fr/fbbesancon/fbbesancon.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_besancon",
            ),
            "fbbourgogne": Station(
                title="ICI Bourgogne",
                stream_url="https://stream.radiofrance.fr/fbbourgogne/fbbourgogne.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_bourgogne",
            ),
            "fbbreizizel": Station(
                title="ICI Breizh Izel",
                stream_url="https://stream.radiofrance.fr/fbbreizizel/fbbreizizel.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_breizh_izel",
            ),
            "fbchampagne": Station(
                title="ICI Champagne-Ardenne",
                stream_url="https://stream.radiofrance.fr/fbchampagne/fbchampagne.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_champagne_ardenne",
            ),
            "fbcotentin": Station(
                title="ICI Cotentin",
                stream_url="https://stream.radiofrance.fr/fbcotentin/fbcotentin.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_cotentin",
            ),
            "fbcreuse": Station(
                title="ICI Creuse",
                stream_url="https://stream.radiofrance.fr/fbcreuse/fbcreuse.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_creuse",
            ),
            "fbdromeardeche": Station(
                title="ICI Drôme Ardèche",
                stream_url="https://stream.radiofrance.fr/fbdromeardeche/fbdromeardeche.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_drome_ardeche",
            ),
            "fbelsass": Station(
                title="ICI Elsass",
                stream_url="https://stream.radiofrance.fr/fbelsass/fbelsass.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_elsass",
            ),
            "fbgardlozere": Station(
                title="ICI Gard Lozère",
                stream_url="https://stream.radiofrance.fr/fbgardlozere/fbgardlozere.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_gard_lozere",
            ),
            "fbgascogne": Station(
                title="ICI Gascogne",
                stream_url="https://stream.radiofrance.fr/fbgascogne/fbgascogne.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_gascogne",
            ),
            "fbgironde": Station(
                title="ICI Gironde",
                stream_url="https://stream.radiofrance.fr/fbgironde/fbgironde.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_gironde",
            ),
            "fbherault": Station(
                title="ICI Hérault",
                stream_url="https://stream.radiofrance.fr/fbherault/fbherault.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_herault",
            ),
            "fbisere": Station(
                title="ICI Isère",
                stream_url="https://stream.radiofrance.fr/fbisere/fbisere.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_isere",
            ),
            "fblarochelle": Station(
                title="ICI La Rochelle",
                stream_url="https://stream.radiofrance.fr/fblarochelle/fblarochelle.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_la_rochelle",
            ),
            "fblimousin": Station(
                title="ICI Limousin",
                stream_url="https://stream.radiofrance.fr/fblimousin/fblimousin.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_limousin",
            ),
            "fbloireocean": Station(
                title="ICI Loire Océan",
                stream_url="https://stream.radiofrance.fr/fbloireocean/fbloireocean.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_loire_ocean",
            ),
            "fbsudlorraine": Station(
                title="ICI Lorraine (Meurthe-et-Moselle et Vosges)",
                stream_url="https://stream.radiofrance.fr/fbsudlorraine/fbsudlorraine.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_sudlorraine",
            ),
            "fblorrainenord": Station(
                title="ICI Lorraine (Moselle et Pays Haut)",
                stream_url="https://stream.radiofrance.fr/fblorrainenord/fblorrainenord.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_lorraine_nord",
            ),
            "fbmaine": Station(
                title="ICI Maine",
                stream_url="https://stream.radiofrance.fr/fbmaine/fbmaine.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_maine",
            ),
            "fbmayenne": Station(
                title="ICI Mayenne",
                stream_url="https://stream.radiofrance.fr/fbmayenne/fbmayenne.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_mayenne",
            ),
            "fbnord": Station(
                title="ICI Nord",
                stream_url="https://stream.radiofrance.fr/fbnord/fbnord.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_nord",
            ),
            "fbbassenormandie": Station(
                title="ICI Normandie (Calvados - Orne)",
                stream_url="https://stream.radiofrance.fr/fbbassenormandie/fbbassenormandie.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_normandie_caen",
            ),
            "fbhautenormandie": Station(
                title="ICI Normandie (Seine-Maritime - Eure)",
                stream_url="https://stream.radiofrance.fr/fbhautenormandie/fbhautenormandie.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_normandie_rouen",
            ),
            "fbtoulouse": Station(
                title="ICI Occitanie",
                stream_url="https://stream.radiofrance.fr/fbtoulouse/fbtoulouse.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_toulouse",
            ),
            "fborleans": Station(
                title="ICI Orléans",
                stream_url="https://stream.radiofrance.fr/fborleans/fborleans.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_orleans",
            ),
            "fb1071": Station(
                title="ICI Paris Île-de-France",
                stream_url="https://stream.radiofrance.fr/fb1071/fb1071.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_paris",
            ),
            "fbpaysbasque": Station(
                title="ICI Pays Basque",
                stream_url="https://stream.radiofrance.fr/fbpaysbasque/fbpaysbasque.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_pays_basque",
            ),
            "fbpaysdauvergne": Station(
                title="ICI Pays d'Auvergne",
                stream_url="https://stream.radiofrance.fr/fbpaysdauvergne/fbpaysdauvergne.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_pays_d_auvergne",
            ),
            "fbpaysdesavoie": Station(
                title="ICI Pays de Savoie",
                stream_url="https://stream.radiofrance.fr/fbpaysdesavoie/fbpaysdesavoie.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_pays_de_savoie",
            ),
            "fbperigord": Station(
                title="ICI Périgord",
                stream_url="https://stream.radiofrance.fr/fbperigord/fbperigord.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_perigord",
            ),
            "fbpicardie": Station(
                title="ICI Picardie",
                stream_url="https://stream.radiofrance.fr/fbpicardie/fbpicardie.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_picardie",
            ),
            "fbpoitou": Station(
                title="ICI Poitou",
                stream_url="https://stream.radiofrance.fr/fbpoitou/fbpoitou.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_poitou",
            ),
            "fbprovence": Station(
                title="ICI Provence",
                stream_url="https://stream.radiofrance.fr/fbprovence/fbprovence.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_provence",
            ),
            "fbfrequenzamora": Station(
                title="ICI RCFM",
                stream_url="https://stream.radiofrance.fr/fbfrequenzamora/fbfrequenzamora.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_rcfm",
            ),
            "fbroussillon": Station(
                title="ICI Roussillon",
                stream_url="https://stream.radiofrance.fr/fbroussillon/fbroussillon.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_roussillon",
            ),
            "fbstetienne": Station(
                title="ICI Saint-Étienne Loire",
                stream_url="https://stream.radiofrance.fr/fbstetienne/fbstetienne.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_saint_etienne_loire",
            ),
            "fbtouraine": Station(
                title="ICI Touraine",
                stream_url="https://stream.radiofrance.fr/fbtouraine/fbtouraine.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_touraine",
            ),
            "fbvaucluse": Station(
                title="ICI Vaucluse",
                stream_url="https://stream.radiofrance.fr/fbvaucluse/fbvaucluse.m3u8",
                brand_id="francebleu",
                brand_name="francebleu_vaucluse",
            ),
        },
    ),
    "monpetitfranceinter": Brand(
        title="Mon Petit France Inter",
        stations={
            "monpetitfranceinter": Station(
                title="Mon Petit France Inter",
                stream_url="https://stream.radiofrance.fr/monpetitfranceinter/monpetitfranceinter.m3u8",
                brand_id="monpetitfranceinter",
                brand_name="monpetitfranceinter",
            )
        },
    ),
    "mouv": Brand(
        title="Mouv'",
        stations={
            "mouv": Station(
                title="Mouv'",
                stream_url="https://stream.radiofrance.fr/mouv/mouv.m3u8",
                brand_id="mouv",
                brand_name="mouv",
            )
        },
    ),
}
