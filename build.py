#!/usr/bin/env python3
"""Render the portfolio from confirmed credits and local image metadata."""
import html
import json
import re
from datetime import date
from hashlib import sha256
from pathlib import Path

from search_pages import HOME_DESCRIPTION, asset_url, faq_html, graph, json_text, page_head, render_search_pages, site_links
from services import AVAILABILITY, HOME_FAQ, SERVICES
from studio_credits import CREDIT_GROUPS, studio_groups_html
from measurement import measurement_markup
from seo_content import PRODUCTS

OUT = Path(__file__).resolve().parent
e = html.escape
image_manifest = json.loads((OUT / "photos/optimized/manifest.json").read_text())
asset_versions = {name: sha256((OUT / name).read_bytes()).hexdigest()[:12]
                  for name in ("styles.css", "main.js")}
profile_path = "output/pdf/jean-pierre-boutros-profile.pdf"
profile_bytes = (OUT / profile_path).read_bytes()
profile_url = f"{profile_path}?v={sha256(profile_bytes).hexdigest()[:12]}"
profile_size = f"{len(profile_bytes) / 1024:.0f} KB"

# Keep existing collaborations. Only state specific roles supported by the bio.
artists = [
    "Nancy Ajram", "Marcel Khalifé", "Georges Wassouf", "Carole Samaha", "Cyrine Abdel Nour",
    "Abeer Nehme", "Maya Diab", "Adam", "Al Shami", "Melhem Zein",
    "Ramy Ayyach", "Al Walid Hallani", "Zade Dirani", "Joseph Attiye", "Georges Nehme",
    "Salim Assaf", "Marwan Chami", "Nader Khoury", "Mazeej", "Cartoon Orchestra", "Macadi Nahhas",
    "Tania Saleh", "Remi Bandali", "Rasha Rizk", "Yara", "Leen Hayek",
    "Salah El Kurdi", "Charbel Rouhana", "Chantal Bitar", "Carlos Azar",
    "Ziad Bourji", "Sarina Cross", "Ziad Jamal", "Mouhamad Khairy", "Mohammed Islam",
    "Manel Mallat", "Faraj Hanna", "Mike Massy", "Ria Ellinidou", "Marina Viotti",
    "Lebanese National Philharmonic Orchestra", "RY X", "Qatar Philharmonic Orchestra",
    "Marwan Khoury", "Boudchart",
]

# Captions describe visible content, without guessing venues or artists.
gallery = [
    ("the-eighties-knockout-kuwait-2026.jpg", "The Eighties… The Knockout", "Signed production artwork above a cast photograph for The Eighties… The Knockout in Kuwait", "FOH engineer · Kuwait, 2026"),
    ("marina-viotti-zouk-mikael-2026.jpg", "Marina Viotti · Opera gala", "Front-of-house mixing console facing the illuminated stage at the Beirut International Opera Festival gala in Zouk Mikael", "FOH engineer · Zouk Mikael, 2026"),
    ("cartoon-orchestra-kuwait-2025.jpg", "Cartoon Orchestra", "Cartoon Orchestra production poster displayed at Sheikh Jaber Al-Ahmad Cultural Centre in Kuwait", "FOH engineer · Kuwait, 2025"),
    ("al-sharq-symphony-istanbul-2017.jpg", "Al Sharq Symphony", "Orchestra and choir performing Al Sharq Symphony in Istanbul, from Al Sharq Youth’s official concert video", "FOH engineer · Istanbul, 2017"),
    ("abeer-nehme-qatar-philharmonic-2026.jpg", "Abeer Nehme · Qatar Philharmonic", "Abeer Nehme singing on stage with the Qatar Philharmonic Orchestra at U VENUE in Doha, 23 January 2026", "FOH engineer · U VENUE, Doha, 2026"),
    ("nancy-ajram-baligh-hamdi-riyadh-2023.jpg", "Nancy Ajram · Baligh Hamdi Night", "Nancy Ajram performing with orchestral musicians at Baligh Hamdi Night in Riyadh, 9 November 2023", "Nancy Ajram’s monitor engineer · Riyadh, 2023"),
    ("nancy-ajram-warda-night-jeddah-2024.jpg", "Nancy Ajram · Warda Night", "Nancy Ajram on stage with orchestral musicians at Warda Night in Jeddah, 4 July 2024", "Nancy Ajram’s monitor engineer · Jeddah, 2024"),
    ("nancy-ajram-arab-stars-riyadh-2023.jpg", "Nancy Ajram · Night of Arab Stars", "Nancy Ajram singing with dancers and musicians at Night of Arab Stars in Riyadh, 31 December 2023", "Nancy Ajram’s monitor engineer · Riyadh Season, 2023"),
    ("lebanese-philharmonic-diman-2026.jpg", "Lebanese Philharmonic · Diman", "Lebanese National Philharmonic Orchestra performing beneath an illuminated cross at the Patriarchal Summer Residence in Diman", "FOH engineer · Diman, 26 July 2026"),
    ("nancy-ajram-olympia-paris-2022.jpg", "Nancy Ajram · L’Olympia", "Nancy Ajram singing in a red gown with her band at L’Olympia in Paris, 10 June 2022", "FOH engineer · Paris, 2022"),
    ("marcel-khalife-muscat-2019.jpg", "Marcel Khalifé · Muscat", "Marcel Khalifé singing and playing the oud during his September 2019 concerts at the Royal Opera House of Musical Arts in Muscat", "FOH engineer · Muscat, Oman, 2019"),
    ("nancy-ajram-expo-dubai-2021.jpg", "Nancy Ajram · Expo 2020 Dubai", "Nancy Ajram singing with her band beneath the Al Wasl Plaza dome during Infinite Nights at Expo 2020 Dubai, 12 November 2021", "Nancy Ajram’s monitor engineer · Dubai, 2021"),
    ("abeer-nehme-ehdeniyat-2025.jpg", "Abeer Nehme · Ehdeniyat 2025", "Abeer Nehme singing with musicians and a dancer at Ehdeniyat International Festival, 25 July 2025", "FOH engineer · Ehden, Lebanon, 2025"),
    ("al-shami-ehdeniyat-2025.jpg", "Al Shami · Ehdeniyat 2025", "Al Shami performing amid stage effects and LED screens at Ehdeniyat International Festival, 3 August 2025", "FOH engineer · Ehden, Lebanon, 2025"),
    ("adam-ehdeniyat-2025.jpg", "Adam · Ehdeniyat 2025", "Adam singing with musicians behind him at Ehdeniyat International Festival, 31 July 2025", "Monitor engineer for Adam · Ehden, Lebanon, 2025"),
    ("live-outdoor-foh-night.jpg", "At the desk", "Jean-Pierre Boutros mixing an outdoor concert at night", "Live sound"),
    ("foh-pov-theater-stage.jpg", "A view from front of house", "Mixing console facing an illuminated theatre stage", "Live sound"),
    ("concert-arena-led-screens.jpg", "Sound at scale", "Concert stage with large LED screens, seen from the audience", "Live production"),
    ("studio-manley-outboard.jpg", "The studio details", "Hands adjusting Manley outboard audio equipment", "Studio"),
    ("foh-church-concert-organ.jpg", "Every room has a voice", "Front-of-house console during a concert in a church", "Live sound"),
    ("pope-leo-waterfront.jpg", "Papal visit, 2025", "Stage prepared for Pope Leo XIV’s 2025 visit to Lebanon", "Lebanon"),
    ("foh-orchestra-ornate-backdrop.jpg", "An orchestral perspective", "Mixing console overlooking orchestral musicians on stage", "Live sound"),
    ("midas-heritage-console.jpg", "Behind the mix", "Midas Heritage mixing console and production screens", "Live production"),
    ("foh-concert-hall-aerial.jpg", "From the back of the room", "Concert hall and stage viewed from above the front-of-house position", "Live sound"),
    ("marcel-khalife-amman-citadel-2016.jpg", "Marcel Khalifé · Amman Citadel", "Marcel Khalifé singing and playing the oud at centre stage under white beams and green lighting at Amman Citadel in 2016", "Monitor & recording engineer · Amman, Jordan, 2016"),
    ("abeer-nehme-baalbeck-2016.jpg", "Abeer Nehme · Baalbeck", "Abeer Nehme singing in a purple dress against the illuminated stone architecture of the Temple of Bacchus in Baalbeck", "FOH engineer · Baalbeck, Lebanon, 2016"),
    ("beiteddine-marco-polo-2013.jpg", "On the Steps of Marco Polo · Beiteddine", "Beiteddine Art Festival 2013 production artwork for On the Steps of Marco Polo, featuring Rafic Ali Ahmad, Abeer Nehme and Charbel Rouhana", "Audio technical supervision · Beiteddine, Lebanon, 2013"),
    ("carole-samaha-golden-album-2023.jpg", "Carole Samaha · Golden Album", "Official cover artwork for Carole Samaha’s Golden Album, released in 2023", "Mixing & mastering · Album, 2023"),
    ("zade-dirani-dbayeh-2018.jpg", "Zade Dirani · Dbayeh", "Event artwork for Zade Dirani at Palais des Congrès, Dbayeh, on 11 October 2018", "FOH mixing · Dbayeh, Lebanon, 2018"),
    ("zade-dirani-amman-2019.jpg", "Zade Dirani · The Hope Concert", "Zade Dirani at the piano in his official video of the 22 February 2019 fundraising concert in Amman", "FOH mixing · Amman, Jordan, 2019"),
    ("marcel-khalife-baalbeck-2019.jpg", "Marcel Khalifé · Baalbeck", "Marcel Khalifé singing and playing the oud with an orchestra and choir against the illuminated stone architecture of Baalbeck, from the festival archive", "FOH mixing · Baalbeck, Lebanon, 2019"),
    ("nancy-ajram-jounieh-2022.jpg", "Nancy Ajram · Bnoss Jounieh", "Nancy Ajram singing in a green dress in front of the crowd in her official Bnoss Jounieh 2022 concert video", "FOH mixing · Jounieh, Lebanon, 2022"),
    ("mazeej-ndu-2019.jpg", "Mazeej by Lucas Sakr · NDU", "Original Mazeej on Stage event artwork showing a grand piano in the NDU theatre and the date 11 March 2019", "FOH engineer · Zouk Mosbeh, Lebanon, 2019"),
    ("beirut-the-sea-lover-2019.jpg", "Beirut the Sea Lover", "A sunset, sailing ships and the Beirut cityscape projected onto the Roman Baths staircase during Beirut the Sea Lover, from the Beirut Spring Festival archive", "3D sound mixing · Beirut, Lebanon, 2019"),
    ("tarteeb-shareet-qncc-doha-2026.webp", "Shareet · Tarteeb", "Shareet promotional artwork showing a cassette tape on a vintage taxi beside Doha’s waterfront, with Tarteeb and Qatar Calendar logos and the QNCC event date", "FOH engineer · Al Mayassa Theatre, QNCC, Doha · 14 November 2026"),
    ("ry-x-qatar-philharmonic-doha-2026.webp", "RY X · Qatar Philharmonic Orchestra", "RY X wearing a black hat and coat against a textured blue-grey background, in the official Doha Film Festival event portrait", "FOH engineer · Doha Film Festival · QNCC, Doha · 23 November 2026"),
    ("ry-x-foh-console-performance-2026.jpg", "RY X · From front of house", "A digital mixing console with three illuminated screens facing the warm-lit stage during the RY X concert", "Concert production · 2026"),
    ("ry-x-foh-console-stage-2026.jpg", "RY X · The desk and the stage", "The front-of-house mixing console and control screens overlooking musicians on the RY X concert stage", "Concert production · 2026"),
    ("ry-x-production-blue-light-2026.jpg", "RY X · Behind the scenes", "Two people posing beside a production camera under blue stage lighting at the RY X concert", "Concert production · 2026"),
    ("ry-x-backstage-portrait-2026.jpg", "RY X · Backstage", "Two people standing together backstage at the RY X concert, one wearing a wide-brimmed brown hat", "Concert production · 2026"),
]
tv = [
    ("MTV Lebanon", "Hek Menghanni", "Music television"),
    ("Abu Dhabi TV", "Ghanni Al Aali", "Music television"),
    ("Al Mayadeen TV", "Ethnophilia", "Music documentary series"),
]
zyn = PRODUCTS
navigation = [("work", "Selected work"), ("credits", "Credits"), ("about", "About"),
              ("zynforge", "Zynforge"), ("gallery", "Gallery"), ("contact", "Contact")]

baligh_coverage_url = "https://www.sayidaty.net/مشاهير/مشاهير-العرب/1692211-بالصور-7-فنانين-و185-عازفاً-بموسم-الرياض-ما-الأغاني-التي-اختاروها-في"
warda_coverage_url = "https://aawsat.com/يوميات-الشرق/5037424-ليلة-وردة-سهرة-باذخة-الجمال-لعشاق-الطرب-على-مسرح-أرينا"
arab_stars_coverage_url = "https://www.sayidaty.net/مشاهير/مشاهير-العرب/1711121-بالفيديو-والصور-تفاصيل-حفلة-ليلة-نجمات-العرب-في-الرياض"
arab_stars_photo_url = "https://www.aljamila.com/node/791121/بسعر-خيالي-نانسي-عجرم-تألقت-بفستان-أسود-شفاف-في-ليلة-نجمات-العرب%C2%A0"
diman_coverage_url = "https://bkerki.org/news-article/امسية-موسيقية-بعنوان-عهد-أبدي/"
olympia_coverage_url = "https://www.parisbouge.com/events/234789"
olympia_photo_url = "https://www.filfan.com/news/147643"
muscat_programme_url = "https://rohmuscat.org.om/en/performance/performance-detail?i=404"
muscat_photo_url = "https://www.omanobserver.om/article/23830/Main/marcel-khalife-created-his-own-global-sound-world"
expo_coverage_url = "https://virtualexpodubai.com/listen-watch/events/infinite-nights-starring-ragheb-alama-and-nancy-ajram"
ehdeniyat_programme_url = "https://lebanonuntravelled.com/ehdeniyat-international-festival-2025/"
abeer_ehdeniyat_coverage_url = "https://today.lorientlejour.com/article/1471284/at-ehdeniyat-abeer-nehme-reaches-saltana.html"
shami_ehdeniyat_coverage_url = "https://www.cairo24.com/2256107"
adam_ehdeniyat_coverage_url = "https://aghaniaghani.com/news/regional-celebrities/آدم-يُشعل-مسرح-إهدنيات-الدولي-بلحظات-إ/"
adam_ehdeniyat_gallery_url = "https://www.beiruting.com/events/43820/adam-at-ehdeniyat-festival"
amman_programme_url = "https://jordantimes.com/news/local/jordan-host-international-artists-bands-summer-remember%E2%80%99"
amman_photo_url = "https://www.alibarqawistudios.com/music-festivals"
baalbeck_programme_url = "https://www.baalbeck.org.lb/programs/abeer-nehme/"
baalbeck_photo_url = "https://www.baalbeck.org.lb/highlights/?program=highlights#798"
baalbeck_date_url = "https://www.ticketingboxoffice.com/media/Events-Media/9012/en"
beiteddine_programme_url = "https://www.ticketingboxoffice.com/media/Events-Media/6577/en"
golden_album_url = "https://music.apple.com/us/album/golden-album/1675126762"
zade_dbayeh_programme_url = "https://www.ticketingboxoffice.com/media/Events-Media/11365/en"
zade_amman_programme_url = "https://www.khcc.jo/en/news/under-the-patronage-of-hrh-princess-ghida-talal-khcf-to-hold-charity-concert-with-renowned-pianist-and-composer-zade-dirani"
zade_amman_video_url = "https://www.youtube.com/watch?v=pkbnvbAltXk"
marcel_baalbeck_programme_url = "https://www.baalbeck.org.lb/programs/marcel-khalife/"
marcel_baalbeck_photo_url = "https://www.baalbeck.org.lb/highlights/?program=highlights#2615"
nancy_jounieh_programme_url = "https://www.ticketingboxoffice.com/media/we-are-lebanon-18-aug-22-thurs/19612/en"
nancy_jounieh_video_url = "https://www.youtube.com/watch?v=blbqRLqgoEU"
mazeej_ndu_programme_url = "https://www.ticketingboxoffice.com/media/mazeej-11-mar19-mon/11892/en"
beirut_sea_lover_programme_url = "https://www.beirutspringfestival.org/beirut-the-sea-lover/2019/en"

new_nancy_event_images = {
    "nancy-alamein-2023.jpg",
    "nancy-alula-2024.jpg",
    "nancy-ayla-aqaba-2022.jpg",
    "nancy-byblos-2024.jpg",
    "nancy-casino-liban-2023.jpg",
    "nancy-houston-2023.jpg",
    "nancy-kuwait-february-2023.jpg",
    "nancy-las-vegas-2023.jpg",
    "nancy-mississauga-2024.jpg",
    "nancy-montreal-2023.jpg",
    "nancy-qatar-fashion-2022.jpg",
    "nancy-red-sea-2022.jpg",
    "nancy-riyadh-august-2024.jpg",
    "nancy-riyadh-february-2024.jpg",
    "nancy-soundstorm-2021.jpg",
    "nancy-temecula-2023.jpg",
}

gallery_sources = {
    "marwan-khoury-casino-du-liban-2026.webp": {
        "name": "PGM / Beiruting", "label": "Event artwork",
        "alt": "Marwan Khoury event artwork for the 18 and 19 December concerts at Casino du Liban Theatre",
        "url": "https://www.beiruting.com/events/44990/marwan-khoury-at-casino-du-liban",
        "image_url": "https://api.beiruting.com/images/1862x873xi/Events-P-1110-639274969933884956.webp",
    },
    "boudchart-beirut-hall-2026.webp": {
        "name": "Beirut Hall / Beiruting", "label": "Event artwork",
        "alt": "Boudchart concert artwork for Beirut Hall on 26 December, showing the artist against a gold background",
        "url": "https://www.beiruting.com/events/45051/boudchart-at-beirut-hall",
        "image_url": "https://api.beiruting.com/images/1862x873xi/Screenshot-2026-11-26-080953.webp",
    },
    "nancy-qatar-fashion-2022.jpg": {"name": "Event video", "url": "https://www.youtube.com/watch?v=XUktgK78xCI", "label": "Event image"},
    "nancy-ayla-aqaba-2022.jpg": {"name": "Concert video", "url": "https://www.youtube.com/watch?v=sL7DQgGiyWo", "label": "Event image"},
    "nancy-red-sea-2022.jpg": {"name": "Event video", "url": "https://www.youtube.com/watch?v=YOxaZOChS5c", "label": "Event image"},
    "nancy-kuwait-february-2023.jpg": {"name": "Event video", "url": "https://www.youtube.com/watch?v=6aK9mujPSTw", "label": "Event image"},
    "nancy-riyadh-february-2024.jpg": {"name": "Event video", "url": "https://www.youtube.com/watch?v=v_buJK674M0", "label": "Event image"},
    "nancy-riyadh-august-2024.jpg": {"name": "Event video", "url": "https://www.youtube.com/watch?v=Kq5mpGu7RsU", "label": "Event image"},

    "nancy-soundstorm-2021.jpg": {"name": "Youm7 / Nancy Ajram", "url": "https://www.youm7.com/story/2021/12/20/نانسى-عجرم-تتألق-بحفل-ميدل-بيست-قصتى-مع-الجمهور-السعودى/5586355/", "label": "Concert photo"},
    "nancy-alamein-2023.jpg": {"name": "Concert footage", "url": "https://www.youtube.com/watch?v=IK67qrxpQ9o", "label": "Event image"},
    "nancy-casino-liban-2023.jpg": {"name": "Concert footage", "url": "https://www.youtube.com/watch?v=xSX1PCJ4SB4", "label": "Event image"},
    "nancy-alula-2024.jpg": {"name": "Concert footage", "url": "https://www.youtube.com/watch?v=2d3lg6h-M6g", "label": "Event image"},
    "nancy-byblos-2024.jpg": {"name": "Event artwork", "url": "https://www.ticketingboxoffice.com/media/byb-nancy-ajram/21446/en", "label": "Event image"},

    "nancy-houston-2023.jpg": {"name": "Concert video", "url": "https://www.youtube.com/watch?v=8sRSNSKCwsI", "label": "Event image"},
    "nancy-montreal-2023.jpg": {"name": "Concert video", "url": "https://www.youtube.com/watch?v=lw2oNHJqJm4", "label": "Event image"},
    "nancy-las-vegas-2023.jpg": {"name": "Artist’s concert post", "url": "https://x.com/NancyAjram/status/1637562201295798279", "label": "Event image"},
    "nancy-mississauga-2024.jpg": {"name": "Event listing", "url": "https://mississaugasec.com/events/nancy-ajram/", "label": "Event image"},

    "cartoon-orchestra-doha-2025.png": {"name": "Qatar National Convention Centre", "url": "https://www.qncc.qa/event-details/cartoon-orchestra", "label": "Event artwork"},
    "charbel-rouhana-aub-echo-2026.jpg": {"name": "American University of Beirut", "url": "https://x.com/AUB_Lebanon/status/2012108040846348529", "label": "Event artwork"},
    "ry-x-qatar-philharmonic-doha-2026.webp": {
        "name": "Doha Film Institute / Doha Film Festival",
        "url": "https://www.dohafilm.com/en/contents/A0A4FC92-BFC5-42C2-8DCA-B1F276B632C8",
        "image_url": "https://my.dohafilminstitute.com/filmimages/img/B118C153-A775-4DC3-A28F-FE6786FE4FCE.webp",
    },
    "tarteeb-shareet-qncc-doha-2026.webp": {
        "name": "Tarteeb / Qatar Calendar · via 25° North",
        "url": "https://www.25north.qa/en/events/shareet-80s-90s-concert-qncc-2026",
        "image_url": "https://www.25north.qa/_img/1600/events/shareet-80s-90s-concert-qncc-2026.webp",
        "label": "Artwork",
    },
    "beirut-the-sea-lover-2019.jpg": {
        "name": "Beirut Spring Festival",
        "url": beirut_sea_lover_programme_url,
        "image_url": "https://irp.cdn-website.com/3428af66/dms3rep/multi/opt/Beirut%2Bthe%2BSea%2BLover%2B2019-%2BBSF2019-%2BPhotos%2BA-1920w.jpg",
    },
    "mazeej-ndu-2019.jpg": {
        "name": "Mazeej / NDU / Ticketing Box Office",
        "url": mazeej_ndu_programme_url,
        "image_url": "https://cdn.ticketingboxoffice.com/uploadImages/EventsPics/Events-P-11892-636839265094787064.jpg",
        "label": "Artwork",
    },
    "marcel-khalife-baalbeck-2019.jpg": {
        "name": "Baalbeck International Festival",
        "url": marcel_baalbeck_photo_url,
        "image_url": "https://www.baalbeck.org.lb/wp-content/uploads/2016/05/marcel-khalife.jpg",
    },
    "nancy-ajram-jounieh-2022.jpg": {
        "name": "Nancy Ajram · Official concert video",
        "url": nancy_jounieh_video_url,
        "image_url": "https://i.ytimg.com/vi/blbqRLqgoEU/maxresdefault.jpg",
        "label": "Video image",
    },
    "zade-dirani-dbayeh-2018.jpg": {
        "name": "Taawon Lebanon / Ticketing Box Office",
        "url": zade_dbayeh_programme_url,
        "image_url": "https://cdn.ticketingboxoffice.com/uploadImages/EventsPics/Events-P-11365-636718247930309696.jpg",
        "label": "Artwork",
    },
    "zade-dirani-amman-2019.jpg": {
        "name": "Zade Dirani · Official concert video",
        "url": zade_amman_video_url,
        "image_url": "https://i.ytimg.com/vi/pkbnvbAltXk/maxresdefault.jpg",
        "label": "Video image",
    },
    "marcel-khalife-amman-citadel-2016.jpg": {
        "name": "Ali Barqawi Studios",
        "url": amman_photo_url,
        "image_url": "https://images.squarespace-cdn.com/content/v1/52a47d3de4b06e67e555171a/1604348542791-XRIIAD43439NZXZLL331/Ali-Barqawi-Studios-Art-Series-Music-Event-Amman-Citadel-Festival-Marcel-Khalifeh-Jordan-2016-053.jpg",
    },
    "abeer-nehme-baalbeck-2016.jpg": {
        "name": "Baalbeck International Festival",
        "url": baalbeck_photo_url,
        "image_url": "https://www.baalbeck.org.lb/wp-content/uploads/2016/05/abeernehme2016-1.jpg",
    },
    "beiteddine-marco-polo-2013.jpg": {
        "name": "Beiteddine Art Festival / Ticketing Box Office",
        "url": beiteddine_programme_url,
        "image_url": "https://cdn.ticketingboxoffice.com/uploadImages/EventsPics/B-6577-635035519961590527.JPG",
    },
    "carole-samaha-golden-album-2023.jpg": {
        "name": "Carole Samaha / Apple Music",
        "url": golden_album_url,
        "image_url": "https://is1-ssl.mzstatic.com/image/thumb/Music116/v4/61/42/c0/6142c0a7-45d9-3fcd-49e0-c1f3cabb1671/cover.jpg/600x600bf-60.jpg",
    },
    "abeer-nehme-ehdeniyat-2025.jpg": {
        "name": "Ehdeniyat Festival / L’Orient-Le Jour",
        "url": abeer_ehdeniyat_coverage_url,
        "image_url": "https://s.lorientlejour.com/storage/attachments/1472/PIE_9590_836549.jpg/r/2400/PIE_9590_836549.jpg",
    },
    "al-shami-ehdeniyat-2025.jpg": {
        "name": "Cairo24",
        "url": shami_ehdeniyat_coverage_url,
        "image_url": "https://www.cairo24.com/Upload/libfiles/163/0/191.jpg",
    },
    "adam-ehdeniyat-2025.jpg": {
        "name": "Beiruting",
        "url": adam_ehdeniyat_gallery_url,
        "image_url": "https://api.beiruting.com/images/1210x807xi/527531944_1336761888016831_8705915139313954408_n.webp",
    },
    "nancy-ajram-expo-dubai-2021.jpg": {
        "name": "Expo 2020 Dubai / Virtual Expo",
        "url": expo_coverage_url,
        "image_url": "https://images.ctfassets.net/opz1rk40r4ou/1Z8NDz0CUIBH8xHsnKBvCu/e7dab9c5f3fa9c5b5cc9fd1912a19dbd/Expo_Nights_Nancy_54.jpg?fm=jpg&q=90&w=1600",
    },
    "nancy-ajram-olympia-paris-2022.jpg": {
        "name": "FilFan",
        "url": olympia_photo_url,
        "image_url": "https://media.filfan.com/NewsPics/FilfanNew/large/389566_0.PNG",
    },
    "marcel-khalife-muscat-2019.jpg": {
        "name": "Oman Observer",
        "url": muscat_photo_url,
        "image_url": "https://www.omanobserver.om/uploads/imported_images/uploads/2019/09/IMG_4593.jpg",
    },
    "nancy-ajram-arab-stars-riyadh-2023.jpg": {
        "name": "Rotana Live / Al Jamila",
        "url": arab_stars_photo_url,
        "image_url": "https://static.aljamila.com/styles/1100x732_scale/public/2024-01/نانسي%20عجرم%20-%20الصورة%20من%20الحساب%20الرسمي%20لحفلات%20روتانا%20على%20إنستجرام_0.jpg",
    },
    "nancy-ajram-baligh-hamdi-riyadh-2023.jpg": {
        "name": "Benchmark / Sayidaty",
        "url": baligh_coverage_url,
        "image_url": "https://static.sayidaty.net/2023-11/298244.jpg",
    },
    "nancy-ajram-warda-night-jeddah-2024.jpg": {
        "name": "Asharq Al-Awsat",
        "url": warda_coverage_url,
        "image_url": "https://static.srpcdigital.com/2024-07/704233.jpeg",
    },
    "abeer-nehme-qatar-philharmonic-2026.jpg": {
        "name": "U Events / U VENUE",
        "url": "https://uevents.me/en/events/abeer-nehme-with-qatar-philharmonic-orchestra",
        "image_url": "https://uevents.me/storage/372/81dae70b-e952-4a5d-82c4-1eefb0fa1753.jpg",
    },
    "al-sharq-symphony-istanbul-2017.jpg": {
        "name": "Al Sharq Youth",
        "url": "https://www.youtube.com/watch?v=hAZbbyPg7GE",
        "image_url": "https://i.ytimg.com/vi/hAZbbyPg7GE/maxresdefault.jpg",
    },
}


def image(filename, alt, *, css="", sizes="100vw", eager=False, position=None):
    """Use responsive assets while keeping the HTML build dependency-free."""
    info = image_manifest[filename]
    variants = info["variants"]
    for variant in variants:
        if not (OUT / variant["src"]).is_file():
            raise FileNotFoundError(f"Run optimize_images.py: {variant['src']}")
    default = next((v for v in variants if v["width"] >= 960), variants[-1])
    srcset = ", ".join(f"{asset_url(v['src'])} {v['width']}w" for v in variants)
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    position_attr = f' style="object-position:{e(position)}"' if position else ''
    return (f'<img class="{e(css)}"{position_attr} src="{e(asset_url(default["src"]))}" '
            f'srcset="{e(srcset)}" sizes="{e(sizes)}" alt="{e(alt)}" '
            f'width="{info["width"]}" height="{info["height"]}" '
            f'{loading} decoding="async" />')


def nav_links(css=""):
    return "\n".join(f'<a href="#{key}" class="{css if key == "contact" else ""}">{label}</a>'
                     for key, label in navigation)


artist_projects = {
    "Marwan Khoury": ("marwan-khoury-casino-du-liban-2026", "Monitor engineer · Casino du Liban, 2026"),
    "Boudchart": ("boudchart-beirut-hall-2026", "FOH engineer · Beirut Hall, 2026"),
    "RY X": ("ry-x-qatar-philharmonic-doha", "FOH engineer · Doha Film Festival, 2026"),
    "Qatar Philharmonic Orchestra": ("ry-x-qatar-philharmonic-doha", "FOH engineer · RY X, Doha Film Festival, 2026"),
    "Al Shami": ("ehdeniyat-al-shami", "FOH engineer · Ehdeniyat, 2025"),
    "Adam": ("ehdeniyat-adam", "Monitor engineer · Ehdeniyat, 2025"),
    "Lebanese National Philharmonic Orchestra": ("lebanese-philharmonic-diman", "FOH engineer · Diman, 2026"),
    "Nancy Ajram": ("nancy-ajram-olympia", "FOH & monitor engineer · 2021–24"),
    "Abeer Nehme": ("abeer-nehme-baalbeck", "FOH engineer · Baalbeck, Qatar & Ehden"),
    "Marcel Khalifé": ("marcel-khalife-baalbeck", "FOH, monitors & recording · Istanbul, Muscat, Baalbeck & Amman"),
    "Charbel Rouhana": ("charbel-rouhana-aub-2026", "FOH engineer · AUB, Beirut, 2026"),
    "Carole Samaha": ("carole-samaha-golden-album", "Mixing & mastering · Golden Album, 2023"),
    "Zade Dirani": ("zade-dirani-dbayeh", "FOH mixing · Dbayeh, 2018 & Amman, 2019"),
    "Mazeej": ("mazeej-ndu", "FOH engineer · NDU, 2019"),
    "Marina Viotti": ("marina-viotti", "FOH engineer · Lebanon, 2026"),
    "Cartoon Orchestra": ("cartoon-orchestra", "FOH engineer · Kuwait, 2025"),
}
studio_artists = {artist: group for group in CREDIT_GROUPS for artist in group["artists"]}
artist_html = "\n".join(
    f'<li><a href="#{artist_projects[name][0]}">{e(name)}<span class="credit-role">{e(artist_projects[name][1])}</span></a></li>'
    if name in artist_projects else
    f'<li><a href="/studio-credits/#{studio_artists[name]["id"]}">{e(name)}<span class="credit-role">{e(studio_artists[name]["works"][0]["role"])}</span></a></li>'
    if name in studio_artists else
    f'<li>{e(name)}</li>' for name in artists)
tv_html = "\n".join(f'''<li class="broadcast-row">
  <span class="tv-channel">{e(channel)}</span>
  <h4>{e(title)}</h4><span class="broadcast-format">{e(kind)}</span>
</li>''' for channel, title, kind in tv)
zyn_html = "\n".join(f'''<article class="product-card">
  {image(filename, "", css="zyn-icon", sizes="64px")}
  <p class="product-category">{e(category)}</p>
  <h3><a href="/audio-software-developer/#{slug}">{e(title)}</a></h3><p>{e(description)}</p>
</article>''' for slug, filename, title, category, description in zyn)

gallery_items = []
gallery_data = []
for index, (filename, title, alt, context) in enumerate(gallery):
    full = image_manifest[filename]["variants"][-1]
    source = gallery_sources.get(filename)
    credit_text = f" · Image: {source['name']}" if source else ""
    credit_html = (f'<a class="image-credit" href="{e(source["url"])}" target="_blank" rel="noopener noreferrer">Image: {e(source["name"])}<span class="sr-only"> (opens in a new tab)</span></a>' if source else "")
    gallery_data.append({"src": asset_url(full["src"]), "alt": alt, "caption": f"{title} · {context}{credit_text}",
                         "width": full["width"], "height": full["height"]})
    poster_class = " gallery-card--poster" if filename in ("the-eighties-knockout-kuwait-2026.jpg", "cartoon-orchestra-kuwait-2025.jpg", "beiteddine-marco-polo-2013.jpg", "carole-samaha-golden-album-2023.jpg", "zade-dirani-dbayeh-2018.jpg", "mazeej-ndu-2019.jpg", "tarteeb-shareet-qncc-doha-2026.webp") else ""
    featured_attribute = ' data-gallery-featured' if index in (15, 18, 36, 37, 38, 39) else ''
    position = "50% 25%" if filename in ("ry-x-production-blue-light-2026.jpg", "ry-x-backstage-portrait-2026.jpg") else None
    gallery_items.append(f'''<figure class="gallery-card{poster_class}"{featured_attribute}>
  <a class="gallery-item" href="{e(asset_url(full["src"]))}" data-gallery-index="{index}"
     aria-label="Enlarge photo: {e(alt)}" aria-haspopup="dialog" aria-controls="lightbox">
    {image(filename, alt, sizes="(max-width: 980px) 50vw, 33vw", position=position)}
    <span class="gallery-expand" aria-hidden="true">↗</span>
  </a>
  <figcaption><span>{e(title)}</span><span>{e(context)}{credit_html}</span></figcaption>
</figure>''')

# Lead with the working side of the performance; retain every photograph in the viewer.
gallery_items.sort(key=lambda item: 'data-gallery-featured' not in item)


PROJECT_DETAILS = f'''
        <!-- Event context: JACC's official listing, event 599. FOH role confirmed by Jean-Pierre. -->
        <article class="project-feature project-feature--kuwait" id="the-eighties" aria-labelledby="eighties-title" data-reveal>
          <figure class="project-poster">
            <a href="{e(gallery_data[0]['src'])}" data-gallery-index="0" aria-label="Enlarge the signed artwork and cast photograph for The Eighties… The Knockout" aria-haspopup="dialog" aria-controls="lightbox">
              {image("the-eighties-knockout-kuwait-2026.jpg", "Signed production artwork and cast photograph for The Eighties… The Knockout in Kuwait", sizes="(max-width: 760px) 100vw, 50vw")}
            </a>
            <figcaption>Signed production artwork &amp; cast photograph · Kuwait, 2026</figcaption>
          </figure>
          <div class="project-copy">
            <p class="project-index">01 <span>Front-of-house engineering</span></p>
            <h3 id="eighties-title">The Eighties…<br /><em>The Knockout.</em></h3>
            <p class="project-title-ar" lang="ar" dir="rtl">الثمانينات.. الضربة القاضية</p>
            <p>Front-of-house engineering for the 2026 return of this live musical production at the National Theatre, Sheikh Jaber Al-Ahmad Cultural Centre, Kuwait.</p>
            <p>A journey through the music and television memories of the 1980s, presented as part of the centre’s tenth-anniversary celebrations.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>National Theatre · JACC</dd></div><div><dt>Location &amp; date</dt><dd>Kuwait · October 2026</dd></div></dl>
            <a class="text-link" href="https://tickets.jacc-kw.com/event/info/the-eighties--the-knockout/599" target="_blank" rel="noopener noreferrer">Explore the production <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Production details · Official JACC listing</p>
          </div>
        </article>
        <div class="event-grid" data-reveal-group>
          <!-- Gala date, venue and programme: BIOFC's official first-edition page. FOH role confirmed by Jean-Pierre. -->
          <article class="project-event" id="marina-viotti" aria-labelledby="marina-title" data-reveal>
            <a class="event-media" href="{e(gallery_data[1]['src'])}" data-gallery-index="1" aria-label="Enlarge the front-of-house photograph from the Marina Viotti opera gala" aria-haspopup="dialog" aria-controls="lightbox">
              {image("marina-viotti-zouk-mikael-2026.jpg", "Front-of-house console overlooking the opera gala at Zouk Mikael’s Roman Amphitheatre", sizes="(max-width: 760px) 100vw, 50vw")}
              <span class="gallery-expand" aria-hidden="true">↗</span>
            </a>
            <div class="project-copy">
              <p class="project-index">02 <span>Front-of-house engineering · Opera</span></p>
              <h3 id="marina-title">Marina Viotti.<br /><em>Opera under the stars.</em></h3>
              <p>FOH engineering for the inaugural gala of the Beirut International Opera Festival &amp; Competition, headlined by mezzo-soprano Marina Viotti at Zouk Mikael’s Roman Amphitheatre.</p>
              <p>The open-air programme combined choral and symphonic performances.</p>
              <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>Roman Amphitheatre, Zouk Mikael</dd></div><div><dt>Date</dt><dd>8 September 2026 · Lebanon</dd></div></dl>
              <a class="text-link" href="https://beirutoperafestival.com/the-festival/first-edition-2026/" target="_blank" rel="noopener noreferrer">Explore the inaugural gala <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
              <p class="source-note">Programme details · Beirut International Opera Festival &amp; Competition</p>
            </div>
          </article>
          <!-- Programme and date: JACC's official 2025–26 season calendar, page 7. -->
          <article class="project-event" id="cartoon-orchestra" aria-labelledby="cartoon-title" data-reveal>
            <a class="event-media event-media--poster" href="{e(gallery_data[2]['src'])}" data-gallery-index="2" aria-label="Enlarge the Cartoon Orchestra production poster from Kuwait" aria-haspopup="dialog" aria-controls="lightbox">
              {image("cartoon-orchestra-kuwait-2025.jpg", "Cartoon Orchestra poster at JACC, showing the concert date of 4 October 2025", sizes="(max-width: 760px) 100vw, 50vw")}
              <span class="gallery-expand" aria-hidden="true">↗</span>
            </a>
            <div class="project-copy">
              <p class="project-index">03 <span>Front-of-house engineering · Orchestra</span></p>
              <h3 id="cartoon-title">Cartoon Orchestra.<br /><em>Memories, live.</em></h3>
              <p class="project-title-ar" lang="ar" dir="rtl">أوركسترا الكرتون</p>
              <p>FOH engineering for Cartoon Orchestra at the National Theatre, Sheikh Jaber Al-Ahmad Cultural Centre, Kuwait.</p>
              <p>The production revisited the themes and scores of Arabic and international animated series, combining live orchestral music with visual storytelling.</p>
              <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>National Theatre · JACC</dd></div><div><dt>Date</dt><dd>4 October 2025 · Kuwait</dd></div></dl>
              <a class="text-link" href="https://jacc-kw.com/survey/calen/JACC_Season_Calendar_25-26.pdf#page=7" target="_blank" rel="noopener noreferrer">View the official programme <span aria-hidden="true">↗</span><span class="sr-only"> (PDF opens in a new tab)</span></a>
              <p class="source-note">Production details · JACC 2025–26 season calendar</p>
            </div>
          </article>
          <!-- Official Al Sharq Youth coverage identifies this as the 2017 Istanbul concert, not the later upload date. -->
          <article class="project-event" id="al-sharq-symphony" aria-labelledby="al-sharq-title" data-reveal>
            <a class="event-media event-media--concert" href="{e(gallery_data[3]['src'])}" data-gallery-index="3" aria-label="Enlarge the Al Sharq Symphony concert image, credited to Al Sharq Youth" aria-haspopup="dialog" aria-controls="lightbox">
              {image("al-sharq-symphony-istanbul-2017.jpg", "Orchestra and choir on stage at Al Sharq Symphony, Istanbul, 2017 — image from Al Sharq Youth’s official concert video", sizes="(max-width: 760px) 100vw, 50vw")}
              <span class="gallery-expand" aria-hidden="true">↗</span>
            </a>
            <div class="project-copy">
              <p class="project-index">04 <span>Front-of-house engineering · Symphony</span></p>
              <h3 id="al-sharq-title">Al Sharq<br /><em>Symphony.</em></h3>
              <p>FOH engineering for Marcel Khalifé and the Istanbul Philharmonic Orchestra.</p>
              <p>The concert was presented as part of the Al Sharq Youth Annual Conference in Istanbul in 2017.</p>
              <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Location &amp; year</dt><dd>Istanbul, Turkey · 2017</dd></div></dl>
              <a class="text-link" href="https://www.youtube.com/watch?v=hAZbbyPg7GE" target="_blank" rel="noopener noreferrer">Watch the concert <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
              <p class="source-note">Image &amp; official concert coverage: <a href="https://youth.sharqforum.org/asy-gallery/al-sharq-symphony-marcel-khalife-and-istanbul-philharmonic-orchestra-conducted-by-lubnan-baalbaki/" target="_blank" rel="noopener noreferrer">Al Sharq Youth<span class="sr-only"> (opens in a new tab)</span></a></p>
            </div>
          </article>
          <!-- Date, venue and repertoire: Qatar Philharmonic Orchestra. FOH role confirmed by Jean-Pierre. -->
          <article class="project-event" id="abeer-nehme-qatar" aria-labelledby="abeer-title" data-reveal>
            <a class="event-media event-media--concert" href="{e(gallery_data[4]['src'])}" data-gallery-index="4" aria-label="Enlarge Abeer Nehme performing with the Qatar Philharmonic Orchestra in Doha" aria-haspopup="dialog" aria-controls="lightbox">
              {image("abeer-nehme-qatar-philharmonic-2026.jpg", "Abeer Nehme performing with the Qatar Philharmonic Orchestra at U VENUE, Doha, 23 January 2026 — photo by U Events / U VENUE", sizes="(max-width: 760px) 100vw, 50vw")}
              <span class="gallery-expand" aria-hidden="true">↗</span>
            </a>
            <div class="project-copy">
              <p class="project-index">05 <span>Front-of-house engineering · Orchestra</span></p>
              <h3 id="abeer-title">Abeer Nehme.<br /><em>With Qatar Philharmonic.</em></h3>
              <p>FOH engineering for Abeer Nehme with the Qatar Philharmonic Orchestra at U VENUE in Doha, Qatar.</p>
              <p>Presented by U Events, the concert brought her original songs and familiar favourites to the stage with live orchestral accompaniment.</p>
              <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>U VENUE · Doha, Qatar</dd></div><div><dt>Date</dt><dd>23 January 2026</dd></div></dl>
              <a class="text-link" href="https://qatarphilharmonicorchestra.org/concert/abeer-nehme-with-qatar-philharmonic-orchestra/" target="_blank" rel="noopener noreferrer">Explore the concert <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
              <p class="source-note">Concert photo: <a href="https://uevents.me/en/events/abeer-nehme-with-qatar-philharmonic-orchestra" target="_blank" rel="noopener noreferrer">U Events / U VENUE<span class="sr-only"> (opens in a new tab)</span></a></p>
            </div>
          </article>
          <!-- Monitor role is specifically for Nancy Ajram; it is not a credit for the whole production. -->
          <article class="project-event" id="baligh-hamdi-night" aria-labelledby="baligh-title" data-reveal>
            <a class="event-media event-media--concert" href="{e(gallery_data[5]['src'])}" data-gallery-index="5" aria-label="Enlarge Nancy Ajram performing with the orchestra at Baligh Hamdi Night in Riyadh" aria-haspopup="dialog" aria-controls="lightbox">
              {image("nancy-ajram-baligh-hamdi-riyadh-2023.jpg", "Nancy Ajram and orchestral musicians at Baligh Hamdi Night, Riyadh, 9 November 2023 — photo by Benchmark, via Sayidaty", sizes="(max-width: 760px) 100vw, 50vw")}
              <span class="gallery-expand" aria-hidden="true">↗</span>
            </a>
            <div class="project-copy">
              <p class="project-index">06 <span>Monitor engineering · Nancy Ajram</span></p>
              <h3 id="baligh-title">Nancy Ajram.<br /><em>Baligh Hamdi Night.</em></h3>
              <p class="project-title-ar" lang="ar" dir="rtl">روائع بليغ حمدي</p>
              <p>Monitor engineering for Nancy Ajram’s performance at Masterpieces of Baligh Hamdi, held at Abu Bakr Salem Theatre in Riyadh.</p>
              <p>Presented during Riyadh Season 2023, the concert celebrated the Egyptian composer’s repertoire with live orchestral performances.</p>
              <dl class="project-details"><div><dt>My role</dt><dd>Monitor engineer for Nancy Ajram</dd></div><div><dt>Venue</dt><dd>Abu Bakr Salem Theatre · Riyadh, Saudi Arabia</dd></div><div><dt>Date</dt><dd>9 November 2023</dd></div></dl>
              <a class="text-link" href="https://www.harpersbazaararabia.com/culture/entertainment/baligh-hamdi-tribute" target="_blank" rel="noopener noreferrer">Explore the tribute <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
              <p class="source-note">Concert photo: <a href="{e(baligh_coverage_url)}" target="_blank" rel="noopener noreferrer">Benchmark, via Sayidaty<span class="sr-only"> (opens in a new tab)</span></a></p>
            </div>
          </article>
          <!-- User confirmed this is the 4 July 2024 Jeddah show; date and venue match GEA's Enjoy listing. -->
          <article class="project-event" id="warda-night" aria-labelledby="warda-title" data-reveal>
            <a class="event-media event-media--concert" href="{e(gallery_data[6]['src'])}" data-gallery-index="6" aria-label="Enlarge Nancy Ajram performing with the orchestra at Warda Night in Jeddah" aria-haspopup="dialog" aria-controls="lightbox">
              {image("nancy-ajram-warda-night-jeddah-2024.jpg", "Nancy Ajram performing with orchestral musicians at Warda Night, Jeddah, 4 July 2024 — photo from Asharq Al-Awsat", sizes="(max-width: 760px) 100vw, 50vw")}
              <span class="gallery-expand" aria-hidden="true">↗</span>
            </a>
            <div class="project-copy">
              <p class="project-index">07 <span>Monitor engineering · Nancy Ajram</span></p>
              <h3 id="warda-title">Nancy Ajram.<br /><em>Warda Night.</em></h3>
              <p class="project-title-ar" lang="ar" dir="rtl">ليلة وردة</p>
              <p>Monitor engineering for Nancy Ajram’s performance at Warda Night, the inaugural concert at Abadi Al Johar Arena in Jeddah.</p>
              <p>The Jeddah Season 2024 tribute celebrated Warda’s repertoire with live orchestral performances.</p>
              <dl class="project-details"><div><dt>My role</dt><dd>Monitor engineer for Nancy Ajram</dd></div><div><dt>Venue</dt><dd>Abadi Al Johar Arena · Jeddah, Saudi Arabia</dd></div><div><dt>Date</dt><dd>4 July 2024</dd></div></dl>
              <a class="text-link" href="https://enjoy.sa/en/events/warda-night/" target="_blank" rel="noopener noreferrer">View the official event listing <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
              <p class="source-note">Concert photo: <a href="{e(warda_coverage_url)}" target="_blank" rel="noopener noreferrer">Asharq Al-Awsat<span class="sr-only"> (opens in a new tab)</span></a></p>
            </div>
          </article>
          <article class="project-event" id="night-of-arab-stars" aria-labelledby="arab-stars-title" data-reveal>
            <a class="event-media event-media--concert" href="{e(gallery_data[7]['src'])}" data-gallery-index="7" aria-label="Enlarge Nancy Ajram performing at Night of Arab Stars in Riyadh" aria-haspopup="dialog" aria-controls="lightbox">
              {image("nancy-ajram-arab-stars-riyadh-2023.jpg", "Nancy Ajram performing with dancers and musicians at Night of Arab Stars, Riyadh, 31 December 2023 — photo by Rotana Live, via Al Jamila", sizes="(max-width: 760px) 100vw, 50vw")}
              <span class="gallery-expand" aria-hidden="true">↗</span>
            </a>
            <div class="project-copy">
              <p class="project-index">08 <span>Monitor engineering · Nancy Ajram</span></p>
              <h3 id="arab-stars-title">Nancy Ajram.<br /><em>Night of Arab Stars.</em></h3>
              <p class="project-title-ar" lang="ar" dir="rtl">ليلة نجمات العرب</p>
              <p>Monitor engineering for Nancy Ajram’s performance at Night of Arab Stars, the Riyadh Season concert welcoming 2024 at Mohammed Abdu Arena.</p>
              <p>The New Year’s Eve programme brought together six Arab vocalists for solo performances and duets.</p>
              <dl class="project-details"><div><dt>My role</dt><dd>Monitor engineer for Nancy Ajram</dd></div><div><dt>Venue</dt><dd>Mohammed Abdu Arena · Riyadh, Saudi Arabia</dd></div><div><dt>Date</dt><dd>31 December 2023</dd></div></dl>
              <a class="text-link" href="{e(arab_stars_coverage_url)}" target="_blank" rel="noopener noreferrer">Explore the concert <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
              <p class="source-note">Concert photo: <a href="{e(arab_stars_photo_url)}" target="_blank" rel="noopener noreferrer">Rotana Live, via Al Jamila<span class="sr-only"> (opens in a new tab)</span></a></p>
            </div>
          </article>
          <article class="project-event" id="lebanese-philharmonic-diman" aria-labelledby="diman-title" data-reveal>
            <a class="event-media event-media--concert" href="{e(gallery_data[8]['src'])}" data-gallery-index="8" aria-label="Enlarge the Lebanese National Philharmonic Orchestra performing in Diman" aria-haspopup="dialog" aria-controls="lightbox">
              {image("lebanese-philharmonic-diman-2026.jpg", "Lebanese National Philharmonic Orchestra at the Patriarchal Summer Residence, Diman, 26 July 2026", sizes="(max-width: 760px) 100vw, 50vw")}
              <span class="gallery-expand" aria-hidden="true">↗</span>
            </a>
            <div class="project-copy">
              <p class="project-index">09 <span>Front-of-house engineering · Orchestra</span></p>
              <h3 id="diman-title">Lebanese Philharmonic.<br /><em>An evening in Diman.</em></h3>
              <p class="project-title-ar" lang="ar" dir="rtl">العهد الأبدي</p>
              <p>FOH engineering for the Lebanese National Philharmonic Orchestra at the Patriarchal Summer Residence in Diman, North Lebanon.</p>
              <p>The open-air concert, titled “Eternal Covenant”, formed part of the celebrations for the beatification of Patriarch Elias Hoayek.</p>
              <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Location &amp; date</dt><dd>Diman, North Lebanon · 26 July 2026</dd></div></dl>
              <a class="text-link" href="{e(diman_coverage_url)}" target="_blank" rel="noopener noreferrer">Read the concert coverage <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
              <p class="source-note">Concert details · Maronite Patriarchate</p>
            </div>
          </article>
          <article class="project-event" id="nancy-ajram-olympia" aria-labelledby="olympia-title" data-reveal>
            <a class="event-media event-media--concert" href="{e(gallery_data[9]['src'])}" data-gallery-index="9" aria-label="Enlarge Nancy Ajram performing at L’Olympia in Paris" aria-haspopup="dialog" aria-controls="lightbox">
              {image("nancy-ajram-olympia-paris-2022.jpg", "Nancy Ajram performing with her band at L’Olympia, Paris, 10 June 2022 — photo via FilFan", sizes="(max-width: 760px) 100vw, 50vw")}
              <span class="gallery-expand" aria-hidden="true">↗</span>
            </a>
            <div class="project-copy">
              <p class="project-index">10 <span>Front-of-house engineering · Nancy Ajram</span></p>
              <h3 id="olympia-title">Nancy Ajram.<br /><em>L’Olympia, Paris.</em></h3>
              <p>FOH engineering for Nancy Ajram’s concert at L’Olympia in Paris on 10 June 2022.</p>
              <p>Her return to the Paris stage followed the release of Nancy 10, with a programme drawn from her repertoire and live band accompaniment.</p>
              <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>L’Olympia · Paris, France</dd></div><div><dt>Date</dt><dd>10 June 2022</dd></div></dl>
              <a class="text-link" href="https://www.youtube.com/watch?v=4l2mWDhjhtk" target="_blank" rel="noopener noreferrer">Watch the official concert recap <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
              <p class="source-note">Concert photo: <a href="{e(olympia_photo_url)}" target="_blank" rel="noopener noreferrer">FilFan<span class="sr-only"> (opens in a new tab)</span></a> · <a href="{e(olympia_coverage_url)}" target="_blank" rel="noopener noreferrer">Event listing<span class="sr-only"> (opens in a new tab)</span></a></p>
            </div>
          </article>
          <article class="project-event" id="marcel-khalife-muscat" aria-labelledby="muscat-title" data-reveal>
            <a class="event-media event-media--concert" href="{e(gallery_data[10]['src'])}" data-gallery-index="10" aria-label="Enlarge Marcel Khalifé performing in Muscat in 2019" aria-haspopup="dialog" aria-controls="lightbox">
              {image("marcel-khalife-muscat-2019.jpg", "Marcel Khalifé singing and playing oud in Muscat, September 2019 — photo from Oman Observer", sizes="(max-width: 760px) 100vw, 50vw")}
              <span class="gallery-expand" aria-hidden="true">↗</span>
            </a>
            <div class="project-copy">
              <p class="project-index">11 <span>Front-of-house engineering · Marcel Khalifé</span></p>
              <h3 id="muscat-title">Marcel Khalifé.<br /><em>Royal Opera House Muscat.</em></h3>
              <p>FOH engineering for Marcel Khalifé at the House of Musical Arts, part of the Royal Opera House Muscat, Oman.</p>
              <p>Presented on 26–27 September 2019, the concerts brought together his voice and oud with live accompaniment, including pianist Rami Khalifé.</p>
              <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>House of Musical Arts · Royal Opera House Muscat</dd></div><div><dt>Location &amp; dates</dt><dd>Muscat, Oman · 26–27 September 2019</dd></div></dl>
              <a class="text-link" href="{e(muscat_programme_url)}" target="_blank" rel="noopener noreferrer">View the official programme <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
              <p class="source-note">Concert photo &amp; review: <a href="{e(muscat_photo_url)}" target="_blank" rel="noopener noreferrer">Oman Observer<span class="sr-only"> (opens in a new tab)</span></a></p>
            </div>
          </article>
          <article class="project-event" id="ehdeniyat-abeer-nehme" aria-labelledby="ehdeniyat-abeer-title" data-reveal>
            <a class="event-media event-media--concert" href="{e(gallery_data[12]['src'])}" data-gallery-index="12" aria-label="Enlarge Abeer Nehme performing at Ehdeniyat 2025" aria-haspopup="dialog" aria-controls="lightbox">
              {image("abeer-nehme-ehdeniyat-2025.jpg", "Abeer Nehme with musicians and a dancer at Ehdeniyat, 25 July 2025 — photo courtesy Ehdeniyat Festival, via L’Orient-Le Jour", sizes="(max-width: 760px) 100vw, 50vw")}
              <span class="gallery-expand" aria-hidden="true">↗</span>
            </a>
            <div class="project-copy">
              <p class="project-index">12 <span>Front-of-house engineering · Festival</span></p>
              <h3 id="ehdeniyat-abeer-title">Abeer Nehme.<br /><em>Ehdeniyat 2025.</em></h3>
              <p>FOH engineering for Abeer Nehme’s concert at Ehdeniyat International Festival in Ehden, North Lebanon, on 25 July 2025.</p>
              <p>Her open-air performance brought together her own songs and a multilingual repertoire, accompanied by musicians and a choir under Marc Abou Naoum.</p>
              <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Festival</dt><dd>Ehdeniyat International Festival · Ehden, Lebanon</dd></div><div><dt>Date</dt><dd>25 July 2025</dd></div></dl>
              <a class="text-link" href="{e(abeer_ehdeniyat_coverage_url)}" target="_blank" rel="noopener noreferrer">Read the concert review <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
              <p class="source-note">Photo: <a href="{e(abeer_ehdeniyat_coverage_url)}" target="_blank" rel="noopener noreferrer">Ehdeniyat Festival, via L’Orient-Le Jour<span class="sr-only"> (opens in a new tab)</span></a> · <a href="{e(ehdeniyat_programme_url)}" target="_blank" rel="noopener noreferrer">Festival programme<span class="sr-only"> (opens in a new tab)</span></a></p>
            </div>
          </article>
          <article class="project-event" id="ehdeniyat-al-shami" aria-labelledby="ehdeniyat-shami-title" data-reveal>
            <a class="event-media event-media--concert" href="{e(gallery_data[13]['src'])}" data-gallery-index="13" aria-label="Enlarge Al Shami performing at Ehdeniyat 2025" aria-haspopup="dialog" aria-controls="lightbox">
              {image("al-shami-ehdeniyat-2025.jpg", "Al Shami performing with stage effects at Ehdeniyat, 3 August 2025 — photo via Cairo24", sizes="(max-width: 760px) 100vw, 50vw")}
              <span class="gallery-expand" aria-hidden="true">↗</span>
            </a>
            <div class="project-copy">
              <p class="project-index">13 <span>Front-of-house engineering · Festival</span></p>
              <h3 id="ehdeniyat-shami-title">Al Shami.<br /><em>Ehdeniyat 2025.</em></h3>
              <p>FOH engineering for Al Shami’s concert at Ehdeniyat International Festival on 3 August 2025, the closing night of the festival’s 21st edition.</p>
              <p>The outdoor production combined his songs with dancers, LED visuals and stage effects in the mountain setting of Ehden, North Lebanon.</p>
              <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Festival</dt><dd>Ehdeniyat International Festival · Ehden, Lebanon</dd></div><div><dt>Date</dt><dd>3 August 2025</dd></div></dl>
              <a class="text-link" href="{e(shami_ehdeniyat_coverage_url)}" target="_blank" rel="noopener noreferrer">Explore the concert coverage <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
              <p class="source-note">Photo: <a href="{e(shami_ehdeniyat_coverage_url)}" target="_blank" rel="noopener noreferrer">Cairo24<span class="sr-only"> (opens in a new tab)</span></a> · <a href="{e(ehdeniyat_programme_url)}" target="_blank" rel="noopener noreferrer">Festival programme<span class="sr-only"> (opens in a new tab)</span></a></p>
            </div>
          </article>
        </div>
        <article class="project-feature project-feature--concert" id="nancy-ajram-expo-dubai" aria-labelledby="expo-title" data-reveal>
          <figure class="project-poster">
            <a href="{e(gallery_data[11]['src'])}" data-gallery-index="11" aria-label="Enlarge Nancy Ajram performing at Expo 2020 Dubai" aria-haspopup="dialog" aria-controls="lightbox">
              {image("nancy-ajram-expo-dubai-2021.jpg", "Nancy Ajram performing with her band at Al Wasl Plaza, Expo 2020 Dubai, 12 November 2021 — photo from Expo 2020 Dubai / Virtual Expo", sizes="(max-width: 760px) 100vw, 50vw")}
            </a>
            <figcaption>Infinite Nights · Al Wasl Plaza · Dubai, 2021</figcaption>
          </figure>
          <div class="project-copy">
            <p class="project-index">14 <span>Monitor engineering · Nancy Ajram</span></p>
            <h3 id="expo-title">Nancy Ajram.<br /><em>Expo 2020 Dubai.</em></h3>
            <p>Monitor engineering for Nancy Ajram’s Infinite Nights performance at Expo 2020 Dubai on 12 November 2021.</p>
            <p>The concert took place beneath the dome of Al Wasl Plaza and was streamed internationally as part of the Expo’s live music series.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>Monitor engineer for Nancy Ajram</dd></div><div><dt>Venue</dt><dd>Al Wasl Plaza · Dubai, UAE</dd></div><div><dt>Date</dt><dd>12 November 2021</dd></div></dl>
            <a class="text-link" href="{e(expo_coverage_url)}" target="_blank" rel="noopener noreferrer">Explore the official concert archive <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Concert photo · Expo 2020 Dubai / Virtual Expo</p>
          </div>
        </article>
        <article class="project-feature project-feature--concert project-feature--portrait" id="ehdeniyat-adam" aria-labelledby="ehdeniyat-adam-title" data-reveal>
          <figure class="project-poster">
            <a href="{e(gallery_data[14]['src'])}" data-gallery-index="14" aria-label="Enlarge Adam performing at Ehdeniyat 2025" aria-haspopup="dialog" aria-controls="lightbox">
              {image("adam-ehdeniyat-2025.jpg", "Adam singing with musicians behind him at Ehdeniyat, 31 July 2025 — photo via Beiruting", sizes="(max-width: 760px) 100vw, 50vw")}
            </a>
            <figcaption>Adam · Ehdeniyat International Festival · 31 July 2025</figcaption>
          </figure>
          <div class="project-copy">
            <p class="project-index">15 <span>Monitor engineering · Adam</span></p>
            <h3 id="ehdeniyat-adam-title">Adam.<br /><em>Ehdeniyat 2025.</em></h3>
            <p>Monitor engineering for Adam’s performance at Ehdeniyat International Festival in Ehden, North Lebanon, on 31 July 2025.</p>
            <p>The evening included songs from his own repertoire and a tribute to Ziad Rahbani.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>Monitor engineer for Adam</dd></div><div><dt>Festival</dt><dd>Ehdeniyat International Festival · Ehden, Lebanon</dd></div><div><dt>Date</dt><dd>31 July 2025</dd></div></dl>
            <a class="text-link" href="{e(adam_ehdeniyat_coverage_url)}" target="_blank" rel="noopener noreferrer">Explore the concert coverage <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Photo: <a href="{e(adam_ehdeniyat_gallery_url)}" target="_blank" rel="noopener noreferrer">Beiruting<span class="sr-only"> (opens in a new tab)</span></a> · <a href="{e(ehdeniyat_programme_url)}" target="_blank" rel="noopener noreferrer">Festival programme<span class="sr-only"> (opens in a new tab)</span></a></p>
          </div>
        </article>
        <article class="project-feature" data-reveal>
          <figure class="project-photo">
            {image("pope-leo-waterfront.jpg", "Stage prepared for Pope Leo XIV’s 2025 visit to Lebanon", sizes="(max-width: 760px) 100vw, 55vw")}
            <figcaption>Papal visit · Lebanon, 2025</figcaption>
          </figure>
          <div class="project-copy">
            <p class="project-index">16 <span>Broadcast sound engineering</span></p>
            <h3>A moment<br /><em>to be heard.</em></h3>
            <p>Broadcast sound engineering for the Papal Mass at Beirut Waterfront during Pope Leo XIV’s 2025 visit to Lebanon.</p>
            <dl class="project-details"><div><dt>Production</dt><dd>Papal Mass</dd></div><div><dt>Location</dt><dd>Beirut, Lebanon · 2025</dd></div></dl>
            <a class="text-link" href="https://www.youtube.com/watch?v=BVXL9Sy_HMo" target="_blank" rel="noopener noreferrer">Watch the official broadcast <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Full production · Vatican News</p>
          </div>
        </article>
        <div class="project-pair" data-reveal-group>
          <article class="project-studio" data-reveal>
            <div class="studio-image">{image("studio-manley-outboard.jpg", "Hands adjusting Manley outboard audio equipment during studio work", sizes="(max-width: 760px) 100vw, 50vw")}</div>
            <div class="project-copy">
              <p class="project-index">17 <span>Recording · Mixing · Mastering</span></p>
              <h3>StudioJPB.<br /><em>Since 2008.</em></h3>
              <p>I founded Studio Jean-Pierre Boutros in Jounieh, Lebanon, as a home for my studio work, from recording sessions to the final master.</p>
              <a class="text-link" href="#about">Meet the engineer <span aria-hidden="true">↗</span></a>
            </div>
          </article>
          <article class="project-integration" data-reveal>
            <p class="project-index">18 <span>Audio system integration</span></p>
            <div class="signal-lines" aria-hidden="true"><span></span><span></span><span></span><span></span><span></span></div>
            <h3>Studio systems.<br /><em>Working together.</em></h3>
            <p>My integration work includes recording facilities such as Merwas Studios in Riyadh and Playsound Studios in Lebanon.</p>
            <div class="integration-credit"><span>Selected facilities</span><p>Merwas Studios <small>Riyadh, Saudi Arabia</small></p><p>Playsound Studios <small>Lebanon</small></p></div>
            <a class="text-link" href="https://www.guinnessworldrecords.com/world-records/723575-largest-music-production-studio" target="_blank" rel="noopener noreferrer">About the Merwas studio <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Merwas was recognised by Guinness World Records as the world’s largest music production studio in 2022.</p>
          </article>
        </div>
'''


PROJECT_DETAILS += f'''
        <!-- Engineering roles confirmed by Jean-Pierre; event dates and context from linked sources. -->
        <article class="project-event" id="marcel-khalife-amman" aria-labelledby="amman-title" data-reveal>
          <a class="event-media event-media--concert" href="{e(gallery_data[24]['src'])}" data-gallery-index="24" aria-label="Enlarge Marcel Khalifé performing in Amman in 2016" aria-haspopup="dialog" aria-controls="lightbox">
            {image("marcel-khalife-amman-citadel-2016.jpg", "Marcel Khalifé performing at Amman Citadel in 2016 — photo by Ali Barqawi", sizes="(max-width: 760px) 100vw, 50vw")}
            <span class="gallery-expand" aria-hidden="true">↗</span>
          </a>
          <div class="project-copy">
            <p class="project-index">19 <span>Monitor engineering &amp; recording · Marcel Khalifé</span></p>
            <h3 id="amman-title">Marcel Khalifé.<br /><em>Amman Citadel.</em></h3>
            <p>Monitor engineering and recording for Marcel Khalifé’s concert at Amman Citadel in Jordan on 13 September 2016.</p>
            <p>The performance formed part of Jordan Festival 2016, organised by Friends of Jordan Festivals at the historic citadel in the heart of Amman.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>Monitor &amp; recording engineer</dd></div><div><dt>Venue</dt><dd>Amman Citadel · Amman, Jordan</dd></div><div><dt>Date</dt><dd>13 September 2016</dd></div></dl>
            <a class="text-link" href="{e(amman_programme_url)}" target="_blank" rel="noopener noreferrer">Read the festival announcement <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Concert photo: <a href="{e(amman_photo_url)}" target="_blank" rel="noopener noreferrer">Ali Barqawi Studios<span class="sr-only"> (opens in a new tab)</span></a> · Event programme: The Jordan Times</p>
          </div>
        </article>
        <article class="project-event" id="abeer-nehme-baalbeck" aria-labelledby="baalbeck-title" data-reveal>
          <a class="event-media event-media--concert" href="{e(gallery_data[25]['src'])}" data-gallery-index="25" aria-label="Enlarge Abeer Nehme performing at the Temple of Bacchus in Baalbeck" aria-haspopup="dialog" aria-controls="lightbox">
            {image("abeer-nehme-baalbeck-2016.jpg", "Abeer Nehme performing at the Temple of Bacchus — photo from Baalbeck International Festival’s 2016 archive", sizes="(max-width: 760px) 100vw, 50vw")}
            <span class="gallery-expand" aria-hidden="true">↗</span>
          </a>
          <div class="project-copy">
            <p class="project-index">20 <span>Front-of-house engineering · Abeer Nehme</span></p>
            <h3 id="baalbeck-title">Abeer Nehme.<br /><em>Baalbeck International Festival.</em></h3>
            <p>FOH engineering for Abeer Nehme’s “Al Mutanabbi… Mousafiran Abadan” at the Temple of Bacchus, Baalbeck, Lebanon, on 19 August 2016.</p>
            <p>The programme followed the journeys of poet Al Mutanabbi through songs and musical traditions from the Arab world, the Mediterranean and beyond, alongside vocal extracts from his poetry.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>Temple of Bacchus · Baalbeck, Lebanon</dd></div><div><dt>Date</dt><dd>19 August 2016</dd></div></dl>
            <a class="text-link" href="{e(baalbeck_programme_url)}" target="_blank" rel="noopener noreferrer">Explore the official programme <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Photo: <a href="{e(baalbeck_photo_url)}" target="_blank" rel="noopener noreferrer">Baalbeck International Festival<span class="sr-only"> (opens in a new tab)</span></a> · <a href="{e(baalbeck_date_url)}" target="_blank" rel="noopener noreferrer">Dated event listing<span class="sr-only"> (opens in a new tab)</span></a></p>
          </div>
        </article>
'''

PROJECT_DETAILS += f'''
        <article class="project-event" id="beiteddine-marco-polo" aria-labelledby="marco-polo-title" data-reveal>
          <a class="event-media event-media--concert" href="{e(gallery_data[26]['src'])}" data-gallery-index="26" aria-label="Enlarge the On the Steps of Marco Polo production artwork" aria-haspopup="dialog" aria-controls="lightbox">
            {image("beiteddine-marco-polo-2013.jpg", gallery[26][2], sizes="(max-width: 760px) 100vw, 50vw")}
            <span class="gallery-expand" aria-hidden="true">↗</span>
          </a>
          <div class="project-copy">
            <p class="project-index">21 <span>Audio technical supervision · Beiteddine Art Festival</span></p>
            <h3 id="marco-polo-title">On the Steps of Marco Polo.<br /><em>Beiteddine Art Festival.</em></h3>
            <p>Audio technical supervision for “On the Steps of Marco Polo: A Musical Journey on the Silk Road,” opening Beiteddine Art Festival on 21–22 June 2013.</p>
            <p>The production featured Abeer Nehme and Charbel Rouhana at Beiteddine Palace.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>Audio technical supervision</dd></div><div><dt>Venue</dt><dd>Beiteddine Palace · Chouf, Lebanon</dd></div><div><dt>Dates</dt><dd>21–22 June 2013</dd></div></dl>
            <a class="text-link" href="{e(beiteddine_programme_url)}" target="_blank" rel="noopener noreferrer">Read the production programme <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Production artwork &amp; programme: Beiteddine Art Festival / Ticketing Box Office</p>
          </div>
        </article>
        <article class="project-event" id="carole-samaha-golden-album" aria-labelledby="golden-title" data-reveal>
          <a class="event-media event-media--concert" href="{e(gallery_data[27]['src'])}" data-gallery-index="27" aria-label="Enlarge Carole Samaha’s Golden Album cover" aria-haspopup="dialog" aria-controls="lightbox">
            {image("carole-samaha-golden-album-2023.jpg", gallery[27][2], sizes="(max-width: 760px) 100vw, 50vw")}
            <span class="gallery-expand" aria-hidden="true">↗</span>
          </a>
          <div class="project-copy">
            <p class="project-index">22 <span>Mixing &amp; mastering · Carole Samaha</span></p>
            <h3 id="golden-title">Carole Samaha.<br /><em>Golden Album.</em></h3>
            <p>Mixing and mastering for Carole Samaha’s Golden Album, released on 3 March 2023.</p>
            <p>The 12-song album pairs her voice with orchestral arrangements. Her official “The Journey” documentary follows the album’s recording and production.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>Mixing &amp; mastering engineer</dd></div><div><dt>Release</dt><dd>Golden Album · Carole Samaha</dd></div><div><dt>Date</dt><dd>3 March 2023</dd></div></dl>
            <a class="text-link" href="{e(golden_album_url)}" target="_blank" rel="noopener noreferrer">Listen to Golden Album <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Album artwork &amp; release details: Carole Samaha / Apple Music · <a href="https://www.youtube.com/watch?v=og3sM9uYQGI" target="_blank" rel="noopener noreferrer">The Journey — official documentary<span class="sr-only"> (opens in a new tab)</span></a></p>
          </div>
        </article>
'''


PROJECT_DETAILS += f'''
        <article class="project-event" id="zade-dirani-dbayeh" aria-labelledby="zade-dbayeh-title" data-reveal>
          <a class="event-media event-media--concert" href="{e(gallery_data[28]['src'])}" data-gallery-index="28" aria-label="Enlarge the Zade Dirani Dbayeh concert artwork" aria-haspopup="dialog" aria-controls="lightbox">
            {image("zade-dirani-dbayeh-2018.jpg", gallery[28][2], sizes="(max-width: 760px) 100vw, 50vw")}
            <span class="gallery-expand" aria-hidden="true">↗</span>
          </a>
          <div class="project-copy">
            <p class="project-index">23 <span>Front-of-house mixing · Zade Dirani</span></p>
            <h3 id="zade-dbayeh-title">Zade Dirani.<br /><em>Palais des Congrès.</em></h3>
            <p>Front-of-house mixing for Zade Dirani’s concert at Palais des Congrès in Dbayeh, Lebanon, on 11 October 2018.</p>
            <p>The concert supported Taawon Lebanon’s education programme to help prevent school dropout.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>Palais des Congrès · Dbayeh, Lebanon</dd></div><div><dt>Date</dt><dd>11 October 2018</dd></div></dl>
            <a class="text-link" href="{e(zade_dbayeh_programme_url)}" target="_blank" rel="noopener noreferrer">Read the concert programme <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Event artwork &amp; programme: Taawon Lebanon / Ticketing Box Office</p>
            <p>Also see <a href="/projects/zade-dirani-amman/">Zade Dirani — The Hope Concert, Amman, 2019</a>.</p>
          </div>
        </article>
        <article class="project-event" id="zade-dirani-amman" aria-labelledby="zade-amman-title" data-reveal>
          <a class="event-media event-media--concert" href="{e(gallery_data[29]['src'])}" data-gallery-index="29" aria-label="Enlarge Zade Dirani in The Hope Concert video" aria-haspopup="dialog" aria-controls="lightbox">
            {image("zade-dirani-amman-2019.jpg", gallery[29][2], sizes="(max-width: 760px) 100vw, 50vw")}
            <span class="gallery-expand" aria-hidden="true">↗</span>
          </a>
          <div class="project-copy">
            <p class="project-index">24 <span>Front-of-house mixing · Zade Dirani</span></p>
            <h3 id="zade-amman-title">Zade Dirani.<br /><em>The Hope Concert.</em></h3>
            <p>Front-of-house mixing for Zade Dirani’s “The Hope Concert” at the Royal Cultural Palace in Amman, Jordan, on 22 February 2019.</p>
            <p>The King Hussein Cancer Foundation presented the concert to support underprivileged patients receiving treatment at the King Hussein Cancer Center.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>Royal Cultural Palace · Al Hussein Youth City, Amman, Jordan</dd></div><div><dt>Date</dt><dd>22 February 2019</dd></div></dl>
            <a class="text-link" href="{e(zade_amman_video_url)}" target="_blank" rel="noopener noreferrer">Watch the official concert highlights <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Video image: Zade Dirani’s official concert video · <a href="{e(zade_amman_programme_url)}" target="_blank" rel="noopener noreferrer">King Hussein Cancer Foundation announcement<span class="sr-only"> (opens in a new tab)</span></a></p>
            <p>Also see <a href="/projects/zade-dirani-dbayeh/">Zade Dirani — Palais des Congrès, Dbayeh, 2018</a>.</p>
          </div>
        </article>
'''


PROJECT_DETAILS += f'''
        <article class="project-event" id="marcel-khalife-baalbeck" aria-labelledby="marcel-baalbeck-title" data-reveal>
          <a class="event-media event-media--concert" href="{e(gallery_data[30]['src'])}" data-gallery-index="30" aria-label="Enlarge Marcel Khalifé in the Baalbeck festival archive" aria-haspopup="dialog" aria-controls="lightbox">
            {image("marcel-khalife-baalbeck-2019.jpg", gallery[30][2], sizes="(max-width: 760px) 100vw, 50vw")}
            <span class="gallery-expand" aria-hidden="true">↗</span>
          </a>
          <div class="project-copy">
            <p class="project-index">25 <span>Front-of-house mixing · Marcel Khalifé</span></p>
            <h3 id="marcel-baalbeck-title">Marcel Khalifé.<br /><em>Ode to a Homeland.</em></h3>
            <p>Front-of-house mixing for Marcel Khalifé’s “Ode to a Homeland,” opening Baalbeck International Festival on 5 July 2019.</p>
            <p>The concert took place on the steps of the Temple of Bacchus in Baalbeck, Lebanon.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>Steps of the Temple of Bacchus · Baalbeck, Lebanon</dd></div><div><dt>Date</dt><dd>5 July 2019</dd></div></dl>
            <a class="text-link" href="{e(marcel_baalbeck_programme_url)}" target="_blank" rel="noopener noreferrer">Explore the official programme <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Programme &amp; archive image: <a href="{e(marcel_baalbeck_photo_url)}" target="_blank" rel="noopener noreferrer">Baalbeck International Festival<span class="sr-only"> (opens in a new tab)</span></a></p>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-jounieh" aria-labelledby="nancy-jounieh-title" data-reveal>
          <a class="event-media event-media--concert" href="{e(gallery_data[31]['src'])}" data-gallery-index="31" aria-label="Enlarge Nancy Ajram in the Bnoss Jounieh concert video" aria-haspopup="dialog" aria-controls="lightbox">
            {image("nancy-ajram-jounieh-2022.jpg", gallery[31][2], sizes="(max-width: 760px) 100vw, 50vw")}
            <span class="gallery-expand" aria-hidden="true">↗</span>
          </a>
          <div class="project-copy">
            <p class="project-index">26 <span>Front-of-house mixing · Nancy Ajram</span></p>
            <h3 id="nancy-jounieh-title">Nancy Ajram.<br /><em>Bnoss Jounieh.</em></h3>
            <p>Front-of-house mixing for Nancy Ajram’s Bnoss Jounieh concert at Fouad Chehab Stadium in Jounieh, Lebanon, on 18 August 2022.</p>
            <p>The “We Are Lebanon” event brought her live performance to the stadium’s outdoor stage. Her official channel features the full concert.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>Fouad Chehab Stadium · Jounieh, Lebanon</dd></div><div><dt>Date</dt><dd>18 August 2022</dd></div></dl>
            <a class="text-link" href="{e(nancy_jounieh_video_url)}" target="_blank" rel="noopener noreferrer">Watch the official full concert <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Video image: Nancy Ajram’s official concert upload · <a href="{e(nancy_jounieh_programme_url)}" target="_blank" rel="noopener noreferrer">Dated event listing<span class="sr-only"> (opens in a new tab)</span></a></p>
          </div>
        </article>
'''


PROJECT_DETAILS += f'''
        <article class="project-event" id="mazeej-ndu" aria-labelledby="mazeej-ndu-title" data-reveal>
          <a class="event-media event-media--concert" href="{e(gallery_data[32]['src'])}" data-gallery-index="32" aria-label="Enlarge the Mazeej on Stage NDU event artwork" aria-haspopup="dialog" aria-controls="lightbox">
            {image("mazeej-ndu-2019.jpg", gallery[32][2], sizes="(max-width: 760px) 100vw, 50vw")}
            <span class="gallery-expand" aria-hidden="true">↗</span>
          </a>
          <div class="project-copy">
            <p class="project-index">27 <span>Front-of-house engineering · Mazeej</span></p>
            <h3 id="mazeej-ndu-title">Mazeej by Lucas Sakr.<br /><em>On Stage at NDU.</em></h3>
            <p>FOH engineering for “Mazeej on Stage” by Lucas Sakr at Notre Dame University–Louaize in Zouk Mosbeh, Lebanon, on 11 March 2019.</p>
            <p>The concert took place at Bechara El Rahi Theater, in collaboration with the NDU School of Music.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>Bechara El Rahi Theater · NDU, Zouk Mosbeh, Lebanon</dd></div><div><dt>Date</dt><dd>11 March 2019</dd></div></dl>
            <a class="text-link" href="{e(mazeej_ndu_programme_url)}" target="_blank" rel="noopener noreferrer">Read the concert programme <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Event artwork &amp; programme: Mazeej / NDU / Ticketing Box Office</p>
          </div>
        </article>
'''


PROJECT_DETAILS += f'''
        <article class="project-event" id="beirut-the-sea-lover" aria-labelledby="beirut-sea-lover-title" data-reveal>
          <a class="event-media event-media--concert" href="{e(gallery_data[33]['src'])}" data-gallery-index="33" aria-label="Enlarge the Beirut the Sea Lover projection at the Roman Baths" aria-haspopup="dialog" aria-controls="lightbox">
            {image("beirut-the-sea-lover-2019.jpg", gallery[33][2], sizes="(max-width: 760px) 100vw, 50vw")}
            <span class="gallery-expand" aria-hidden="true">↗</span>
          </a>
          <div class="project-copy">
            <p class="project-index">28 <span>3D sound mixing · Beirut Spring Festival</span></p>
            <h3 id="beirut-sea-lover-title">Beirut the Sea Lover.<br /><em>Roman Baths.</em></h3>
            <p>3D sound mixing for “Beirut the Sea Lover” at the Roman Baths in downtown Beirut, Lebanon, on 14 June 2019, as part of Beirut Spring Festival.</p>
            <p>The production combined a live concert, storytelling and video mapping to explore Beirut’s history and its relationship with the sea.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>3D sound mixing</dd></div><div><dt>Venue</dt><dd>Roman Baths · Downtown Beirut, Lebanon</dd></div><div><dt>Date</dt><dd>14 June 2019</dd></div></dl>
            <a class="text-link" href="{e(beirut_sea_lover_programme_url)}" target="_blank" rel="noopener noreferrer">Explore the official production archive <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Production image &amp; programme: <a href="{e(beirut_sea_lover_programme_url)}" target="_blank" rel="noopener noreferrer">Beirut Spring Festival<span class="sr-only"> (opens in a new tab)</span></a></p>
          </div>
        </article>
'''


PROJECT_DETAILS += f'''
        <!-- Production context: Tarteeb's Virgin Megastore listing, cross-checked with 25° North. FOH role confirmed by Jean-Pierre on 16 November 2026. -->
        <article class="project-event" id="tarteeb-shareet-doha" aria-labelledby="tarteeb-shareet-title" data-reveal>
          <a class="event-media event-media--poster" href="{e(gallery_data[34]['src'])}" data-gallery-index="34" aria-label="Enlarge the Shareet promotional artwork" aria-haspopup="dialog" aria-controls="lightbox">
            {image("tarteeb-shareet-qncc-doha-2026.webp", gallery[34][2], sizes="(max-width: 760px) 100vw, 50vw")}
            <span class="gallery-expand" aria-hidden="true">↗</span>
          </a>
          <div class="project-copy">
            <p class="project-index">29 <span>Front-of-house engineering · Tarteeb</span></p>
            <h3 id="tarteeb-shareet-title">Shareet.<br /><em>The 80s and 90s Concert.</em></h3>
            <p class="project-title-ar" lang="ar" dir="rtl">شريط الثمانينات والتسعينات</p>
            <p>FOH engineering for Tarteeb’s “Shareet: The 80s and 90s Concert” at Al Mayassa Theatre, Qatar National Convention Centre (QNCC), Doha, Qatar, on 14 November 2026.</p>
            <p>Presented by Tarteeb with support from Qatar Calendar and led by conductor Khaled Nouri, the programme revisited Gulf and Arabic songs from the 1980s and 1990s.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>Al Mayassa Theatre · QNCC, Doha, Qatar</dd></div><div><dt>Date</dt><dd>14 November 2026</dd></div></dl>
            <a class="text-link" href="https://www.25north.qa/en/events/shareet-80s-90s-concert-qncc-2026" target="_blank" rel="noopener noreferrer">Read the event programme <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Promotional artwork: Tarteeb / Qatar Calendar, via <a href="https://www.25north.qa/en/events/shareet-80s-90s-concert-qncc-2026" target="_blank" rel="noopener noreferrer">25° North<span class="sr-only"> (opens in a new tab)</span></a></p>
          </div>
        </article>
'''


PROJECT_DETAILS += f'''
        <!-- Event context: official Doha Film Festival and Qatar Philharmonic Orchestra listings. FOH role confirmed by Jean-Pierre on 23 November 2026. -->
        <article class="project-event" id="ry-x-qatar-philharmonic-doha" aria-labelledby="ry-x-qatar-title" data-reveal>
          <a class="event-media event-media--concert" href="{e(gallery_data[35]['src'])}" data-gallery-index="35" aria-label="Enlarge the official RY X event portrait" aria-haspopup="dialog" aria-controls="lightbox">
            {image("ry-x-qatar-philharmonic-doha-2026.webp", gallery[35][2], sizes="(max-width: 760px) 100vw, 50vw")}
            <span class="gallery-expand" aria-hidden="true">↗</span>
          </a>
          <div class="project-copy">
            <p class="project-index">30 <span>Front-of-house engineering · Doha Film Festival</span></p>
            <h3 id="ry-x-qatar-title">RY X.<br /><em>Qatar Philharmonic Orchestra.</em></h3>
            <p>FOH engineering for RY X with the Qatar Philharmonic Orchestra at Qatar National Convention Centre (QNCC), Auditorium 3, in Doha, Qatar, on 23 November 2026, as part of Doha Film Festival’s DFF Music programme.</p>
            <p>The concert brought RY X’s contemporary songwriting together with the Qatar Philharmonic Orchestra in a symphonic performance.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>Auditorium 3 · Qatar National Convention Centre (QNCC)</dd></div><div><dt>Festival</dt><dd>Doha Film Festival · DFF Music</dd></div><div><dt>Location &amp; date</dt><dd>Doha, Qatar · 23 November 2026</dd></div></dl>
            <a class="text-link" href="https://www.dohafilm.com/en/contents/A0A4FC92-BFC5-42C2-8DCA-B1F276B632C8" target="_blank" rel="noopener noreferrer">Explore the official festival programme <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Event portrait: Doha Film Institute / Doha Film Festival · <a href="https://qatarphilharmonicorchestra.org/concert/ry-x-with-the-qatar-philharmonic-orchestra/" target="_blank" rel="noopener noreferrer">Qatar Philharmonic Orchestra concert listing<span class="sr-only"> (opens in a new tab)</span></a></p>
          </div>
        </article>
'''


PROJECT_DETAILS += f'''
        <article class="project-event" id="charbel-rouhana-aub-2026" aria-labelledby="charbel-aub-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("charbel-rouhana-aub-echo-2026.jpg", "AUB concert poster for Echo – Sadā by Charbel Rouhana, 28 January 2026", sizes="(max-width: 760px) 100vw, 50vw")}
            <figcaption>Concert artwork · American University of Beirut</figcaption>
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>Front-of-house engineering · Beirut</span></p>
            <h3 id="charbel-aub-title">Charbel Rouhana.<br /><em>Echo – Sadā.</em></h3>
            <p>Front-of-house (FOH) sound engineering for Charbel Rouhana’s “Echo – Sadā”, presented by the AUB Zaki Nassif Program for Music as part of its 2025–26 festival, Remembering and Discovering.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>Assembly Hall · American University of Beirut</dd></div><div><dt>Location &amp; date</dt><dd>Beirut, Lebanon · 28 January 2026</dd></div></dl>
            <a class="text-link" href="https://x.com/AUB_Lebanon/status/2012108040846348529" target="_blank" rel="noopener noreferrer">View AUB’s concert announcement <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
'''


PROJECT_DETAILS += f'''
        <article class="project-event" id="cartoon-orchestra-doha-2025" aria-labelledby="cartoon-doha-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("cartoon-orchestra-doha-2025.png", "Cartoon Orchestra artwork for Al Mayassa Theatre at QNCC in Qatar on 17 October 2025", sizes="(max-width: 760px) 100vw, 50vw")}
            <figcaption>Event artwork · Qatar National Convention Centre</figcaption>
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>Front-of-house engineering · Doha</span></p>
            <h3 id="cartoon-doha-title">Cartoon Orchestra.<br /><em>Al Mayassa Theatre.</em></h3>
            <p>Front-of-house (FOH) engineering for Cartoon Orchestra at Al Mayassa Theatre, Qatar National Convention Centre, on 17 October 2025.</p>
            <p>The concert brought Arabic and international animated soundtracks to the stage in orchestral arrangements.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH engineer</dd></div><div><dt>Venue</dt><dd>Al Mayassa Theatre · QNCC</dd></div><div><dt>Location &amp; date</dt><dd>Doha, Qatar · 17 October 2025</dd></div></dl>
            <a class="text-link" href="https://www.qncc.qa/event-details/cartoon-orchestra" target="_blank" rel="noopener noreferrer">View the QNCC event listing <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
'''


PROJECT_DETAILS += f'''
        <article class="project-event" id="nancy-ajram-houston-2023" aria-labelledby="nancy-ajram-houston-2023-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-houston-2023.jpg", "Nancy Ajram concert in Houston, 10 March 2023", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>FOH &amp; monitor engineering · Houston</span></p>
            <h3 id="nancy-ajram-houston-2023-title">Nancy Ajram.<br /><em>Houston.</em></h3>
            <p>Front-of-house and monitor engineering for Nancy Ajram at 713 Music Hall in Houston on 10 March 2023.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH &amp; monitor engineer</dd></div><div><dt>Venue</dt><dd>713 Music Hall</dd></div><div><dt>Location &amp; date</dt><dd>Houston · 10 March 2023</dd></div></dl>
            <a class="text-link" href="https://www.youtube.com/watch?v=8sRSNSKCwsI" target="_blank" rel="noopener noreferrer">Concert video <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-montreal-2023" aria-labelledby="nancy-ajram-montreal-2023-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-montreal-2023.jpg", "Nancy Ajram concert in Montréal, 12 March 2023", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>FOH &amp; monitor engineering · Montréal</span></p>
            <h3 id="nancy-ajram-montreal-2023-title">Nancy Ajram.<br /><em>Montréal.</em></h3>
            <p>Front-of-house and monitor engineering for Nancy Ajram at Salle Wilfrid-Pelletier, Place des Arts in Montréal on 12 March 2023.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH &amp; monitor engineer</dd></div><div><dt>Venue</dt><dd>Salle Wilfrid-Pelletier, Place des Arts</dd></div><div><dt>Location &amp; date</dt><dd>Montréal · 12 March 2023</dd></div></dl>
            <a class="text-link" href="https://www.youtube.com/watch?v=lw2oNHJqJm4" target="_blank" rel="noopener noreferrer">Concert video <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-las-vegas-2023" aria-labelledby="nancy-ajram-las-vegas-2023-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-las-vegas-2023.jpg", "Nancy Ajram concert in Las Vegas, 18 March 2023", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>FOH &amp; monitor engineering · Las Vegas</span></p>
            <h3 id="nancy-ajram-las-vegas-2023-title">Nancy Ajram.<br /><em>Las Vegas.</em></h3>
            <p>Front-of-house and monitor engineering for Nancy Ajram at Encore Theater at Wynn Las Vegas in Las Vegas on 18 March 2023.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH &amp; monitor engineer</dd></div><div><dt>Venue</dt><dd>Encore Theater at Wynn Las Vegas</dd></div><div><dt>Location &amp; date</dt><dd>Las Vegas · 18 March 2023</dd></div></dl>
            <a class="text-link" href="https://x.com/NancyAjram/status/1637562201295798279" target="_blank" rel="noopener noreferrer">Artist’s concert post <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-temecula-2023" aria-labelledby="nancy-ajram-temecula-2023-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-temecula-2023.jpg", "Nancy Ajram concert poster for Pechanga Theater in Temecula on 19 March 2023", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>FOH &amp; monitor engineering · Temecula</span></p>
            <h3 id="nancy-ajram-temecula-2023-title">Nancy Ajram.<br /><em>Temecula.</em></h3>
            <p>Front-of-house and monitor engineering for Nancy Ajram at Pechanga Theater in Temecula on 19 March 2023.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH &amp; monitor engineer</dd></div><div><dt>Venue</dt><dd>Pechanga Theater</dd></div><div><dt>Location &amp; date</dt><dd>Temecula · 19 March 2023</dd></div></dl>
            <a class="text-link" href="https://www.loudmemories.com/concerts/nancy-ajram-at-pechanga-resort-casino-temecula-us-on-19-march-2023-11397626" target="_blank" rel="noopener noreferrer">Concert listing <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-mississauga-2024" aria-labelledby="nancy-ajram-mississauga-2024-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-mississauga-2024.jpg", "Nancy Ajram concert in Mississauga, 2 March 2024", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>FOH &amp; monitor engineering · Mississauga</span></p>
            <h3 id="nancy-ajram-mississauga-2024-title">Nancy Ajram.<br /><em>Mississauga.</em></h3>
            <p>Front-of-house and monitor engineering for Nancy Ajram at Paramount Fine Foods Centre in Mississauga on 2 March 2024.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH &amp; monitor engineer</dd></div><div><dt>Venue</dt><dd>Paramount Fine Foods Centre</dd></div><div><dt>Location &amp; date</dt><dd>Mississauga · 2 March 2024</dd></div></dl>
            <a class="text-link" href="https://mississaugasec.com/events/nancy-ajram/" target="_blank" rel="noopener noreferrer">Event listing <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-alamein-2023" aria-labelledby="nancy-ajram-alamein-2023-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-alamein-2023.jpg", "Nancy Ajram at New Alamein Festival, 28 July 2023", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>FOH &amp; monitor engineering · New Alamein, Egypt</span></p>
            <h3 id="nancy-ajram-alamein-2023-title">Nancy Ajram.<br /><em>New Alamein Festival.</em></h3>
            <p>Front-of-house and monitor engineering for Nancy Ajram at New Alamein Festival in New Alamein, Egypt on 28 July 2023.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH &amp; monitor engineer</dd></div><div><dt>Venue</dt><dd>New Alamein Arena</dd></div><div><dt>Location &amp; date</dt><dd>New Alamein, Egypt · 28 July 2023</dd></div></dl>
            <a class="text-link" href="https://www.youtube.com/watch?v=IK67qrxpQ9o" target="_blank" rel="noopener noreferrer">View event coverage <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-casino-liban-2023" aria-labelledby="nancy-ajram-casino-liban-2023-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-casino-liban-2023.jpg", "Nancy Ajram at Casino du Liban, 3 August 2023", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>FOH &amp; monitor engineering · Jounieh, Lebanon</span></p>
            <h3 id="nancy-ajram-casino-liban-2023-title">Nancy Ajram.<br /><em>Casino du Liban.</em></h3>
            <p>Front-of-house and monitor engineering for Nancy Ajram at Casino du Liban in Jounieh, Lebanon on 3 August 2023.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH &amp; monitor engineer</dd></div><div><dt>Venue</dt><dd>Salle des Ambassadeurs, Casino du Liban</dd></div><div><dt>Location &amp; date</dt><dd>Jounieh, Lebanon · 3 August 2023</dd></div></dl>
            <a class="text-link" href="https://www.youtube.com/watch?v=xSX1PCJ4SB4" target="_blank" rel="noopener noreferrer">View event coverage <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-alula-2024" aria-labelledby="nancy-ajram-alula-2024-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-alula-2024.jpg", "Nancy Ajram at AlUla Moments, 11 January 2024", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>Monitor engineering · AlUla, Saudi Arabia</span></p>
            <h3 id="nancy-ajram-alula-2024-title">Nancy Ajram.<br /><em>AlUla Moments.</em></h3>
            <p>Monitor engineering for Nancy Ajram at AlUla Moments in AlUla, Saudi Arabia on 11 January 2024.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>Monitor engineer</dd></div><div><dt>Venue</dt><dd>Maraya</dd></div><div><dt>Location &amp; date</dt><dd>AlUla, Saudi Arabia · 11 January 2024</dd></div></dl>
            <a class="text-link" href="https://www.youtube.com/watch?v=2d3lg6h-M6g" target="_blank" rel="noopener noreferrer">View event coverage <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-byblos-2024" aria-labelledby="nancy-ajram-byblos-2024-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-byblos-2024.jpg", "Nancy Ajram at Byblos International Festival, 26 July 2024", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>Monitor engineering · Byblos, Lebanon</span></p>
            <h3 id="nancy-ajram-byblos-2024-title">Nancy Ajram.<br /><em>Byblos International Festival.</em></h3>
            <p>Monitor engineering for Nancy Ajram at Byblos International Festival in Byblos, Lebanon on 26 July 2024.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>Monitor engineer</dd></div><div><dt>Venue</dt><dd>Byblos International Festival</dd></div><div><dt>Location &amp; date</dt><dd>Byblos, Lebanon · 26 July 2024</dd></div></dl>
            <a class="text-link" href="https://www.ticketingboxoffice.com/media/byb-nancy-ajram/21446/en" target="_blank" rel="noopener noreferrer">View event coverage <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-soundstorm-2021" aria-labelledby="nancy-ajram-soundstorm-2021-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-soundstorm-2021.jpg", "Nancy Ajram at MDLBEAST Soundstorm in Riyadh on 19 December 2021", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>FOH &amp; monitor engineering · Riyadh</span></p>
            <h3 id="nancy-ajram-soundstorm-2021-title">Nancy Ajram.<br /><em>MDLBEAST Soundstorm.</em></h3>
            <p>Front-of-house and monitor engineering for Nancy Ajram at MDLBEAST Soundstorm in Riyadh, Saudi Arabia, on 19 December 2021.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH &amp; monitor engineer</dd></div><div><dt>Event</dt><dd>MDLBEAST Soundstorm</dd></div><div><dt>Location &amp; date</dt><dd>Riyadh, Saudi Arabia · 19 December 2021</dd></div></dl>
            <a class="text-link" href="https://www.youtube.com/watch?v=ZJInSyrVJb0" target="_blank" rel="noopener noreferrer">View concert footage <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-red-sea-2022" aria-labelledby="nancy-ajram-red-sea-2022-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-red-sea-2022.jpg", "Nancy Ajram at Red Sea Film Festival, 8 December 2022", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>Monitor engineering · Jeddah, Saudi Arabia</span></p>
            <h3 id="nancy-ajram-red-sea-2022-title">Nancy Ajram.<br /><em>Red Sea Film Festival.</em></h3>
            <p>Monitor engineering for Nancy Ajram at Red Sea Film Festival in Jeddah, Saudi Arabia on 8 December 2022.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>Monitor engineer</dd></div><div><dt>Venue</dt><dd>Ritz-Carlton</dd></div><div><dt>Location &amp; date</dt><dd>Jeddah, Saudi Arabia · 8 December 2022</dd></div></dl>
            <a class="text-link" href="https://www.youtube.com/watch?v=YOxaZOChS5c" target="_blank" rel="noopener noreferrer">View event video <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-kuwait-february-2023" aria-labelledby="nancy-ajram-kuwait-february-2023-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-kuwait-february-2023.jpg", "Nancy Ajram at February Kuwait Festival, 10 February 2023", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>Monitor engineering · Kuwait</span></p>
            <h3 id="nancy-ajram-kuwait-february-2023-title">Nancy Ajram.<br /><em>February Kuwait Festival.</em></h3>
            <p>Monitor engineering for Nancy Ajram at February Kuwait Festival in Kuwait on 10 February 2023.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>Monitor engineer</dd></div><div><dt>Venue</dt><dd>Kuwait</dd></div><div><dt>Location &amp; date</dt><dd>Kuwait · 10 February 2023</dd></div></dl>
            <a class="text-link" href="https://www.youtube.com/watch?v=6aK9mujPSTw" target="_blank" rel="noopener noreferrer">View event video <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-riyadh-february-2024" aria-labelledby="nancy-ajram-riyadh-february-2024-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-riyadh-february-2024.jpg", "Nancy Ajram at Riyadh Season, 2 February 2024", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>Monitor engineering · Riyadh, Saudi Arabia</span></p>
            <h3 id="nancy-ajram-riyadh-february-2024-title">Nancy Ajram.<br /><em>Riyadh Season.</em></h3>
            <p>Monitor engineering for Nancy Ajram at Riyadh Season in Riyadh, Saudi Arabia on 2 February 2024.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>Monitor engineer</dd></div><div><dt>Venue</dt><dd>Mohammed Abdu Arena</dd></div><div><dt>Location &amp; date</dt><dd>Riyadh, Saudi Arabia · 2 February 2024</dd></div></dl>
            <a class="text-link" href="https://www.youtube.com/watch?v=v_buJK674M0" target="_blank" rel="noopener noreferrer">View event video <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-riyadh-august-2024" aria-labelledby="nancy-ajram-riyadh-august-2024-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-riyadh-august-2024.jpg", "Nancy Ajram at Kingdom Tour, 16 August 2024", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>Monitor engineering · Riyadh, Saudi Arabia</span></p>
            <h3 id="nancy-ajram-riyadh-august-2024-title">Nancy Ajram.<br /><em>Kingdom Tour.</em></h3>
            <p>Monitor engineering for Nancy Ajram at Kingdom Tour in Riyadh, Saudi Arabia on 16 August 2024.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>Monitor engineer</dd></div><div><dt>Venue</dt><dd>Mohammed Abdu Arena</dd></div><div><dt>Location &amp; date</dt><dd>Riyadh, Saudi Arabia · 16 August 2024</dd></div></dl>
            <a class="text-link" href="https://www.youtube.com/watch?v=Kq5mpGu7RsU" target="_blank" rel="noopener noreferrer">View event video <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-ayla-aqaba-2022" aria-labelledby="nancy-ajram-ayla-aqaba-2022-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-ayla-aqaba-2022.jpg", "Nancy Ajram at Ayla Music Festival, Aqaba, Jordan, 18 June 2022", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>Monitor engineering · Aqaba</span></p>
            <h3 id="nancy-ajram-ayla-aqaba-2022-title">Nancy Ajram.<br /><em>Ayla Music Festival.</em></h3>
            <p>Monitor engineering for Nancy Ajram at Ayla Music Festival in Aqaba, Jordan, on 18 June 2022.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>Monitor engineer</dd></div><div><dt>Venue</dt><dd>Ayla Oasis</dd></div><div><dt>Location &amp; date</dt><dd>Aqaba, Jordan · 18 June 2022</dd></div></dl>
            <a class="text-link" href="https://www.youtube.com/watch?v=sL7DQgGiyWo" target="_blank" rel="noopener noreferrer">View concert video <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
        <article class="project-event" id="nancy-ajram-qatar-fashion-2022" aria-labelledby="nancy-ajram-qatar-fashion-2022-title" data-reveal>
          <figure class="event-media event-media--concert event-media--aub-poster">
            {image("nancy-qatar-fashion-2022.jpg", "Nancy Ajram at Qatar Fashion United, Stadium 974, Doha, 16 December 2022", sizes="(max-width: 760px) 100vw, 50vw")}
          </figure>
          <div class="project-copy">
            <p class="project-index">0 <span>FOH &amp; monitor engineering · Doha</span></p>
            <h3 id="nancy-ajram-qatar-fashion-2022-title">Nancy Ajram.<br /><em>Qatar Fashion United.</em></h3>
            <p>Front-of-house and monitor engineering for Nancy Ajram at Qatar Fashion United by CR Runway at Stadium 974 in Doha on 16 December 2022.</p>
            <dl class="project-details"><div><dt>My role</dt><dd>FOH &amp; monitor engineer</dd></div><div><dt>Venue</dt><dd>Stadium 974</dd></div><div><dt>Location &amp; date</dt><dd>Doha, Qatar · 16 December 2022</dd></div></dl>
            <a class="text-link" href="https://www.youtube.com/watch?v=XUktgK78xCI" target="_blank" rel="noopener noreferrer">View event video <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          </div>
        </article>
'''


# Card summaries stay separate from the full, sourced project descriptions above.
# Tuple fields: anchor, artist/title, production, location/date, role, category, photo, featured.
PROJECT_DETAILS += f'''
        <article class="project-event" id="marwan-khoury-casino-du-liban-2026" aria-labelledby="marwan-casino-title" data-reveal>
          <a class="event-media" href="{asset_url('photos/marwan-khoury-casino-du-liban-2026.webp')}" target="_blank" rel="noopener noreferrer">
            {image("marwan-khoury-casino-du-liban-2026.webp", "Marwan Khoury event artwork advertising the 18 and 19 December concerts at Casino du Liban Theatre", sizes="(max-width: 760px) 100vw, 50vw")}
          </a>
          <div class="project-copy">
            <p class="eyebrow">Casino du Liban Theatre · Lebanon · 18 December 2026</p>
            <h3 id="marwan-casino-title">Marwan Khoury<br /><em>Casino du Liban</em></h3>
            <p class="project-role">Monitor engineer for Marwan Khoury</p>
            <p>Monitor engineering for Marwan Khoury’s concert at Casino du Liban Theatre in Jounieh, Lebanon, on 18 December 2026.</p>
            <p>The performance opened his two-night December engagement at the venue. Jean-Pierre’s credit here covers the 18 December concert.</p>
            <a class="text-link" href="https://www.casinoduliban.com.lb/events" target="_blank" rel="noopener noreferrer">View the venue’s event programme <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Event artwork: PGM, via <a href="https://www.beiruting.com/events/44990/marwan-khoury-at-casino-du-liban" target="_blank" rel="noopener noreferrer">Beiruting<span class="sr-only"> (opens in a new tab)</span></a></p>
          </div>
        </article>
        <article class="project-event" id="boudchart-beirut-hall-2026" aria-labelledby="boudchart-beirut-title" data-reveal>
          <a class="event-media" href="{asset_url('photos/boudchart-beirut-hall-2026.webp')}" target="_blank" rel="noopener noreferrer">
            {image("boudchart-beirut-hall-2026.webp", "Boudchart concert artwork for Beirut Hall on 26 December, showing the artist against a gold background", sizes="(max-width: 760px) 100vw, 50vw")}
          </a>
          <div class="project-copy">
            <p class="eyebrow">Beirut Hall · Sin El Fil, Lebanon · 26 December 2026</p>
            <h3 id="boudchart-beirut-title">Boudchart<br /><em>Beirut Hall</em></h3>
            <p class="project-role">FOH engineer</p>
            <p>Front-of-house engineering for Boudchart’s concert at Beirut Hall Venue, Sin El Fil, Lebanon, on 26 December 2026.</p>
            <p>Jean-Pierre handled the audience mix for this live performance, part of the venue’s December concert programme.</p>
            <a class="text-link" href="https://tickit.co/events/5b4qGwIkXydiYVDXn1lC" target="_blank" rel="noopener noreferrer">View the event listing <span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
            <p class="source-note">Event artwork: Beirut Hall, via <a href="https://www.beiruting.com/events/45051/boudchart-at-beirut-hall" target="_blank" rel="noopener noreferrer">Beiruting<span class="sr-only"> (opens in a new tab)</span></a></p>
          </div>
        </article>
'''

projects = [
    ("the-eighties", "The Eighties… The Knockout", "National Theatre · JACC", "Kuwait · 2026", "FOH engineer", "foh", 0, True),
    ("marina-viotti", "Marina Viotti", "Opera under the stars", "Zouk Mikael · 2026", "FOH engineer", "foh", 1, False),
    ("cartoon-orchestra", "Cartoon Orchestra", "Sheikh Jaber Al-Ahmad Cultural Centre", "Kuwait · 2025", "FOH engineer", "foh", 2, False),
    ("al-sharq-symphony", "Al Sharq Symphony", "Marcel Khalifé & Istanbul Philharmonic", "Istanbul · 2017", "FOH engineer", "foh", 3, False),
    ("abeer-nehme-qatar", "Abeer Nehme", "With the Qatar Philharmonic Orchestra", "Doha · 2026", "FOH engineer", "foh", 4, True),
    ("baligh-hamdi-night", "Nancy Ajram", "Baligh Hamdi Night", "Riyadh · 2023", "Monitor engineer", "monitors", 5, True),
    ("warda-night", "Nancy Ajram", "Warda Night", "Jeddah · 2024", "Monitor engineer", "monitors", 6, False),
    ("night-of-arab-stars", "Nancy Ajram", "Night of Arab Stars · Riyadh Season", "Riyadh · 2023", "Monitor engineer", "monitors", 7, False),
    ("lebanese-philharmonic-diman", "Lebanese Philharmonic", "Eternal Covenant", "Diman · 2026", "FOH engineer", "foh", 8, False),
    ("nancy-ajram-olympia", "Nancy Ajram", "L’Olympia", "Paris · 2022", "FOH engineer", "foh", 9, True),
    ("marcel-khalife-muscat", "Marcel Khalifé", "Royal Opera House Muscat", "Muscat · 2019", "FOH engineer", "foh", 10, True),
    ("ehdeniyat-abeer-nehme", "Abeer Nehme", "Ehdeniyat International Festival", "Ehden · 2025", "FOH engineer", "foh", 12, False),
    ("ehdeniyat-al-shami", "Al Shami", "Ehdeniyat International Festival", "Ehden · 2025", "FOH engineer", "foh", 13, True),
    ("nancy-ajram-expo-dubai", "Nancy Ajram", "Infinite Nights · Expo 2020 Dubai", "Dubai · 2021", "Monitor engineer", "monitors", 11, False),
    ("ehdeniyat-adam", "Adam", "Ehdeniyat International Festival", "Ehden · 2025", "Monitor engineer", "monitors", 14, False),
    ("papal-broadcast", "Papal Mass", "Live broadcast · Beirut Waterfront", "Beirut · 2025", "Broadcast sound engineer", "broadcast", 20, False),
    ("studio-jpb", "StudioJPB", "Recording, mixing & mastering", "Jounieh · Since 2008", "Founder & sound engineer", "studio", 18, False),
    ("studio-integration", "Studio systems", "Merwas Studios & Playsound Studios", "Riyadh & Lebanon", "Audio system integration", "studio", "studio-mixing-console.jpg", False),
    ("marcel-khalife-amman", "Marcel Khalifé", "Amman Citadel · Jordan Festival", "Amman · 2016", "Monitor & recording engineer", "monitors", 24, False),
    ("abeer-nehme-baalbeck", "Abeer Nehme", "Baalbeck International Festival", "Baalbeck · 2016", "FOH engineer", "foh", 25, False),
    ("beiteddine-marco-polo", "On the Steps of Marco Polo", "Abeer Nehme & Charbel Rouhana · Beiteddine", "Beiteddine · 2013", "Audio technical supervision", "technical", 26, False),
    ("carole-samaha-golden-album", "Carole Samaha", "Golden Album", "Album · 2023", "Mixing & mastering engineer", "studio", 27, False),
    ("zade-dirani-dbayeh", "Zade Dirani", "Palais des Congrès", "Dbayeh · 2018", "FOH engineer", "foh", 28, False),
    ("zade-dirani-amman", "Zade Dirani", "The Hope Concert", "Amman · 2019", "FOH engineer", "foh", 29, False),
    ("marcel-khalife-baalbeck", "Marcel Khalifé", "Ode to a Homeland · Baalbeck", "Baalbeck · 2019", "FOH engineer", "foh", 30, False),
    ("nancy-ajram-jounieh", "Nancy Ajram", "Bnoss Jounieh · We Are Lebanon", "Jounieh · 2022", "FOH engineer", "foh", 31, False),
    ("mazeej-ndu", "Mazeej by Lucas Sakr", "On Stage · NDU", "Zouk Mosbeh · 2019", "FOH engineer", "foh", 32, False),
    ("beirut-the-sea-lover", "Beirut the Sea Lover", "Roman Baths · Beirut Spring Festival", "Beirut · 2019", "3D sound mixing", "technical", 33, False),
    ("tarteeb-shareet-doha", "Shareet · Tarteeb", "The 80s and 90s Concert · QNCC", "Doha · 2026", "FOH engineer", "foh", 34, False),
    ("ry-x-qatar-philharmonic-doha", "RY X", "Qatar Philharmonic Orchestra · Doha Film Festival", "Doha · 2026", "FOH engineer", "foh", 35, False),
    ("charbel-rouhana-aub-2026", "Charbel Rouhana", "Echo – Sadā · AUB", "Beirut · 2026", "FOH engineer", "foh", "charbel-rouhana-aub-echo-2026.jpg", False),
    ("cartoon-orchestra-doha-2025", "Cartoon Orchestra", "Al Mayassa Theatre · QNCC", "Doha · 2025", "FOH engineer", "foh", "cartoon-orchestra-doha-2025.png", False),
    ("nancy-ajram-houston-2023", "Nancy Ajram", "713 Music Hall", "Houston · 2023", "FOH & monitor engineer", "foh", "nancy-houston-2023.jpg", False),
    ("nancy-ajram-montreal-2023", "Nancy Ajram", "Salle Wilfrid-Pelletier, Place des Arts", "Montréal · 2023", "FOH & monitor engineer", "foh", "nancy-montreal-2023.jpg", False),
    ("nancy-ajram-las-vegas-2023", "Nancy Ajram", "Encore Theater at Wynn Las Vegas", "Las Vegas · 2023", "FOH & monitor engineer", "foh", "nancy-las-vegas-2023.jpg", False),
    ("nancy-ajram-temecula-2023", "Nancy Ajram", "Pechanga Theater", "Temecula · 2023", "FOH & monitor engineer", "foh", "nancy-temecula-2023.jpg", False),
    ("nancy-ajram-mississauga-2024", "Nancy Ajram", "Paramount Fine Foods Centre", "Mississauga · 2024", "FOH & monitor engineer", "foh", "nancy-mississauga-2024.jpg", False),
    ("nancy-ajram-alamein-2023", "Nancy Ajram", "New Alamein Festival", "New Alamein · 2023", "FOH & monitor engineer", "foh", "nancy-alamein-2023.jpg", False),
    ("nancy-ajram-casino-liban-2023", "Nancy Ajram", "Casino du Liban", "Jounieh · 2023", "FOH & monitor engineer", "foh", "nancy-casino-liban-2023.jpg", False),
    ("nancy-ajram-alula-2024", "Nancy Ajram", "AlUla Moments", "AlUla · 2024", "Monitor engineer", "monitors", "nancy-alula-2024.jpg", False),
    ("nancy-ajram-byblos-2024", "Nancy Ajram", "Byblos International Festival", "Byblos · 2024", "Monitor engineer", "monitors", "nancy-byblos-2024.jpg", False),
    ("nancy-ajram-soundstorm-2021", "Nancy Ajram", "MDLBEAST Soundstorm", "Riyadh · 2021", "FOH & monitor engineer", "foh", "nancy-soundstorm-2021.jpg", False),
    ("nancy-ajram-red-sea-2022", "Nancy Ajram", "Red Sea Film Festival", "Jeddah · 2022", "Monitor engineer", "monitors", "nancy-red-sea-2022.jpg", False),
    ("nancy-ajram-kuwait-february-2023", "Nancy Ajram", "February Kuwait Festival", "Kuwait · 2023", "Monitor engineer", "monitors", "nancy-kuwait-february-2023.jpg", False),
    ("nancy-ajram-riyadh-february-2024", "Nancy Ajram", "Riyadh Season", "Riyadh · 2024", "Monitor engineer", "monitors", "nancy-riyadh-february-2024.jpg", False),
    ("nancy-ajram-riyadh-august-2024", "Nancy Ajram", "Kingdom Tour", "Riyadh · 2024", "Monitor engineer", "monitors", "nancy-riyadh-august-2024.jpg", False),
    ("nancy-ajram-ayla-aqaba-2022", "Nancy Ajram", "Ayla Music Festival", "Aqaba · 2022", "Monitor engineer", "monitors", "nancy-ayla-aqaba-2022.jpg", False),
    ("nancy-ajram-qatar-fashion-2022", "Nancy Ajram", "Qatar Fashion United · Stadium 974", "Doha · 2022", "FOH & monitor engineer", "foh", "nancy-qatar-fashion-2022.jpg", False),
    ("marwan-khoury-casino-du-liban-2026", "Marwan Khoury", "Casino du Liban Theatre", "Jounieh · 2026", "Monitor engineer", "monitors", "marwan-khoury-casino-du-liban-2026.webp", False),
    ("boudchart-beirut-hall-2026", "Boudchart", "Beirut Hall", "Sin El Fil · 2026", "FOH engineer", "foh", "boudchart-beirut-hall-2026.webp", False),
]
# Preserve the precision of the confirmed dates; a year-only credit stays year-only.
# Ongoing studio practices are separate from dated productions.
project_dates = {
    "marwan-khoury-casino-du-liban-2026": ("2026-12-18", "18 December 2026"),
    "boudchart-beirut-hall-2026": ("2026-12-26", "26 December 2026"),
    "nancy-ajram-qatar-fashion-2022": ("2022-12-16", "16 December 2022"),
    "nancy-ajram-ayla-aqaba-2022": ("2022-06-18", "18 June 2022"),
    "nancy-ajram-red-sea-2022": ("2022-12-08", "8 December 2022"),
    "nancy-ajram-kuwait-february-2023": ("2023-02-10", "10 February 2023"),
    "nancy-ajram-riyadh-february-2024": ("2024-02-02", "2 February 2024"),
    "nancy-ajram-riyadh-august-2024": ("2024-08-16", "16 August 2024"),

    "nancy-ajram-soundstorm-2021": ("2021-12-19", "19 December 2021"),
    "nancy-ajram-alamein-2023": ("2023-07-28", "28 July 2023"),
    "nancy-ajram-casino-liban-2023": ("2023-08-03", "3 August 2023"),
    "nancy-ajram-alula-2024": ("2024-01-11", "11 January 2024"),
    "nancy-ajram-byblos-2024": ("2024-07-26", "26 July 2024"),

    "nancy-ajram-houston-2023": ("2023-03-10", "10 March 2023"),
    "nancy-ajram-montreal-2023": ("2023-03-12", "12 March 2023"),
    "nancy-ajram-las-vegas-2023": ("2023-03-18", "18 March 2023"),
    "nancy-ajram-temecula-2023": ("2023-03-19", "19 March 2023"),
    "nancy-ajram-mississauga-2024": ("2024-03-02", "2 March 2024"),
    "cartoon-orchestra-doha-2025": ("2025-10-17", "17 October 2025"),
    "charbel-rouhana-aub-2026": ("2026-01-28", "28 January 2026"),
    "ry-x-qatar-philharmonic-doha": ("2026-11-23", "23 November 2026"),
    "tarteeb-shareet-doha": ("2026-11-14", "14 November 2026"),
    "the-eighties": ("2026-10", "October 2026"),
    "marina-viotti": ("2026-09-08", "8 September 2026"),
    "cartoon-orchestra": ("2025-10-04", "4 October 2025"),
    "al-sharq-symphony": ("2017", "2017"),
    "abeer-nehme-qatar": ("2026-01-23", "23 January 2026"),
    "baligh-hamdi-night": ("2023-11-09", "9 November 2023"),
    "warda-night": ("2024-07-04", "4 July 2024"),
    "night-of-arab-stars": ("2023-12-31", "31 December 2023"),
    "lebanese-philharmonic-diman": ("2026-07-26", "26 July 2026"),
    "nancy-ajram-olympia": ("2022-06-10", "10 June 2022"),
    "marcel-khalife-muscat": ("2019-09-26", "26–27 September 2019"),
    "ehdeniyat-abeer-nehme": ("2025-07-25", "25 July 2025"),
    "ehdeniyat-al-shami": ("2025-08-03", "3 August 2025"),
    "nancy-ajram-expo-dubai": ("2021-11-12", "12 November 2021"),
    "ehdeniyat-adam": ("2025-07-31", "31 July 2025"),
    "papal-broadcast": ("2025", "2025"),
    "marcel-khalife-amman": ("2016-09-13", "13 September 2016"),
    "abeer-nehme-baalbeck": ("2016-08-19", "19 August 2016"),
    "beiteddine-marco-polo": ("2013-06-21", "21–22 June 2013"),
    "carole-samaha-golden-album": ("2023-03-03", "3 March 2023"),
    "zade-dirani-dbayeh": ("2018-10-11", "11 October 2018"),
    "zade-dirani-amman": ("2019-02-22", "22 February 2019"),
    "marcel-khalife-baalbeck": ("2019-07-05", "5 July 2019"),
    "nancy-ajram-jounieh": ("2022-08-18", "18 August 2022"),
    "mazeej-ndu": ("2019-03-11", "11 March 2019"),
    "beirut-the-sea-lover": ("2019-06-14", "14 June 2019"),
}
assert set(project_dates) == {p[0] for p in projects} - {"studio-jpb", "studio-integration"}
card_order = sorted((p[0] for p in projects),
                    key=lambda slug: project_dates.get(slug, ("", ""))[0], reverse=True)
project_years = {slug: project_dates[slug][0][:4] if slug in project_dates else "ongoing"
                 for slug in card_order}
project_numbers = {slug: number for number, slug in enumerate(card_order, 1)}
project_articles = re.findall(r'<article\b[^>]*>.*?</article>', PROJECT_DETAILS, re.S)
if len(project_articles) != len(projects):
    raise ValueError("Project summaries and full descriptions must stay in sync")
project_dialogs = []
project_cards = {}
for project, article in zip(projects, project_articles):
    slug, title, production, location, role, category, photo, featured = project
    article = re.sub(r'(<p class="project-index">)\d+',
                     lambda match: f'{match[1]}{project_numbers[slug]:02d}', article)
    project_articles[projects.index(project)] = article
    opening = re.match(r'<article\b[^>]*>', article)[0]
    article_id = re.search(r'\bid="([^"]+)"', opening)
    if article_id and article_id[1] != slug:
        raise ValueError(f"Project order mismatch: {slug}")
    labelledby = re.search(r'aria-labelledby="([^"]+)"', opening)
    title_id = labelledby[1] if labelledby else f"{slug}-title"
    article = article.replace(opening, re.sub(r'\s(?:id|data-reveal)="[^"]*"|\sdata-reveal(?=[\s>])', '', opening), 1)
    if not labelledby:
        article = article.replace('<h3>', f'<h3 id="{slug}-title">', 1)
    project_dialogs.append(f'''<dialog class="project-dialog" id="{slug}" aria-labelledby="{title_id}" data-project-dialog open>
  <div class="project-dialog-bar"><p>{e(title)}<span>{e(role)}</span></p><button type="button" class="dialog-close" data-close aria-label="Close project">✕</button></div>
  {article}
  <p class="project-permalink"><a class="text-link" href="/projects/{slug}/">Read the full project page <span aria-hidden="true">↗</span></a></p>
</dialog>''')
    filename = gallery[photo][0] if isinstance(photo, int) else photo
    alt = next((entry[2] for entry in gallery if entry[0] == filename),
               "Cartoon Orchestra event artwork for QNCC, Doha" if filename == "cartoon-orchestra-doha-2025.png" else "AUB concert poster for Echo – Sadā by Charbel Rouhana" if filename == "charbel-rouhana-aub-echo-2026.jpg" else f"Nancy Ajram concert event image · {filename}" if filename.startswith("nancy-") else "Studio audio equipment used in Jean-Pierre Boutros’s engineering work")
    source = gallery_sources.get(filename)
    source_html = (f'<p class="portfolio-credit">{e(source.get("label", "Photo"))}: <a href="{e(source["url"])}" target="_blank" rel="noopener noreferrer">{e(source["name"])}<span class="sr-only"> (opens in a new tab)</span></a></p>' if source and filename not in new_nancy_event_images else '')
    alt = gallery_sources.get(filename, {}).get("alt", alt)
    poster_class = ' portfolio-card--poster' if photo in (0, 2, 26, 27, 28, 32, 34, 'charbel-rouhana-aub-echo-2026.jpg', 'cartoon-orchestra-doha-2025.png', 'nancy-temecula-2023.jpg', 'nancy-byblos-2024.jpg', 'marwan-khoury-casino-du-liban-2026.webp', 'boudchart-beirut-hall-2026.webp') else ''
    featured_attr = ' data-featured' if featured else ''
    date_html = (f'<time class="portfolio-date" datetime="{project_dates[slug][0]}">{e(project_dates[slug][1])}</time>'
                 if slug in project_dates else '<span class="portfolio-date">Ongoing practice</span>')
    project_cards[slug] = f'''<article class="portfolio-card{poster_class}" data-project-card="{slug}" data-category="{category}" data-project-year="{project_years[slug]}"{featured_attr}>
  <a class="portfolio-link" href="/projects/{slug}/" data-project-open="{slug}">
    <span class="portfolio-number" aria-hidden="true">{project_numbers[slug]:02d}</span>
    <div class="portfolio-image">
      {image(filename, alt, sizes="(max-width: 360px) 75px, (max-width: 760px) max(82px, calc(28vw - .84rem)), (max-width: 1100px) 180px, 240px")}
    </div>
    <div class="portfolio-copy"><p class="portfolio-location">{e(location.split(' · ')[0])}</p><h3>{e(title)}</h3><p class="portfolio-production">{e(production)}</p><p class="portfolio-role">{e(role)}</p>{date_html}<span class="portfolio-arrow" aria-hidden="true">↗</span></div>
  </a>
{source_html}
</article>'''

year_groups = []
for year in dict.fromkeys(project_years.values()):
    label = "Studio & systems" if year == "ongoing" else year
    year_groups.append(f'<h3 class="portfolio-year" data-project-year-group="{year}">{e(label)}</h3>'
                       + ''.join(project_cards[slug].replace('<h3>', '<h4>').replace('</h3>', '</h4>')
                                 for slug in card_order if project_years[slug] == year))
filter_labels = [("all", "All work"), ("featured", "Featured"), ("foh", "FOH"),
                 ("monitors", "Monitors"), ("broadcast", "Broadcast"), ("studio", "Studio"), ("technical", "Technical")]
filter_buttons = ''.join(f'<button type="button" data-project-filter="{key}" aria-pressed="false" aria-controls="portfolio-grid">{label}</button>' for key, label in filter_labels)
portfolio_html = f'''<div class="portfolio-toolbar">
  <div class="portfolio-filters" role="group" aria-label="Filter projects" hidden>{filter_buttons}</div>
  <p class="portfolio-count" id="portfolio-count" role="status" aria-live="polite" aria-atomic="true">{len(projects)} projects</p>
</div>
<div class="portfolio-order"><span>By year</span><span>Newest first ↓</span></div>
<div class="portfolio-grid" id="portfolio-grid">{''.join(year_groups)}</div>
<div class="portfolio-footer"><p>Concerts / Records / Broadcasts / Systems</p><button class="text-link portfolio-more" type="button" data-show-all-projects hidden>View all {len(projects)} projects <span aria-hidden="true">↗</span></button></div>
<div class="project-details-fallback">{''.join(project_dialogs)}</div>'''

INDEX = f'''<!DOCTYPE html>
<html lang="en">
<head>
  {page_head("/", "Jean-Pierre Boutros | International FOH & Sound Engineer", HOME_DESCRIPTION,
             structured=graph("/", "Jean-Pierre Boutros | International FOH & Sound Engineer", HOME_DESCRIPTION, page_type="ProfilePage"),
             preload_image="live-outdoor-foh-night.jpg", image_sizes="(max-width: 760px) 100vw, 65vw")}
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <div class="progress" aria-hidden="true"></div>
  <nav class="nav" id="nav" aria-label="Primary">
    <a href="#top" class="nav-brand"><img class="nav-logo" src="{asset_url('jpb-monogram.png')}" alt="" width="27" height="32" /><span>Jean-Pierre Boutros<span class="brand-role">Sound engineer</span></span></a>
    <div class="nav-links">{nav_links("nav-contact")}</div>
    <button class="nav-burger" type="button" aria-label="Open navigation" aria-expanded="false" aria-controls="mobileMenu" aria-haspopup="dialog">
      <span></span><span></span><span></span>
    </button>
  </nav>
  <dialog class="mobile-menu" id="mobileMenu" aria-label="Navigation">
    <button type="button" class="dialog-close" data-close aria-label="Close navigation">✕</button>
    <p class="eyebrow">Jean-Pierre Boutros</p>
    <nav aria-label="Mobile">{nav_links("mm-contact")}</nav>
    <p class="menu-location">Lebanon · Working internationally</p>
  </dialog>

  <header class="hero hero--portrait" id="top" tabindex="-1">
    <div class="hero-shell container">
      <div class="hero-masthead">
        <div class="hero-topline"><p class="eyebrow">Sound engineering / Selected portfolio</p><p>Lebanon · International</p></div>
        <h1 class="hero-title"><span>Jean-Pierre</span> <span>Boutros<span class="name-stop">.</span></span></h1>
      </div>
      <div class="hero-content">
        <div class="hero-description">
          <p class="hero-kicker"><span aria-hidden="true">↳</span> At the desk</p>
          <p class="hero-lede">The artist.<br />The room.<br /><span>The details.</span></p>
          <p class="hero-note">Live sound, records and broadcasts.<br />From the first input to the final mix.</p>
        </div>
        <div class="hero-actions">
          <a href="#work" class="btn btn-primary">View the work <span aria-hidden="true">↘</span></a>
          <a href="{e(profile_url)}" class="hero-profile" download="Jean-Pierre-Boutros-Profile.pdf" aria-label="Download professional profile (PDF, 1 page, {profile_size})">Download profile <span aria-hidden="true">↓</span><span class="hero-profile-format">PDF · 1 page</span></a>
        </div>
        <p class="hero-location">Founder, StudioJPB <span aria-hidden="true">/</span> Est. 2008</p>
      </div>
      <figure class="hero-portrait">
        {image("live-outdoor-foh-night.jpg", "Jean-Pierre Boutros at the front-of-house console during an outdoor concert", sizes="(max-width: 760px) 100vw, 65vw", eager=True)}
        <figcaption><span>01 / Field notes</span><span>Jean-Pierre at front of house</span></figcaption>
        <a href="#about" class="hero-about" aria-label="Meet Jean-Pierre Boutros"><span aria-hidden="true">↗</span></a>
      </figure>
    </div>
    <div class="practice-strip container" aria-label="Engineering disciplines"><a href="/live-sound-engineer/"><span>01</span> FOH &amp; monitors</a><a href="/recording-engineer/"><span>02</span> Recording</a><a href="/mixing-mastering/"><span>03</span> Mixing &amp; mastering</a><a href="/broadcast-audio-engineer/"><span>04</span> Broadcast</a></div>
  </header>

  <main id="main" tabindex="-1">
    <section class="section" id="work" aria-labelledby="work-title" tabindex="-1">
      <div class="container">
        <div class="section-heading" data-reveal>
          <div><p class="eyebrow">01 / The project index</p><h2 class="section-title" id="work-title">Selected work<span class="heading-count"> / {len(projects)}</span></h2></div>
          <p class="section-intro">From intimate performances to orchestras and festival stages. Explore the artists, the rooms, and my role in the mix.</p>
        </div>
        {portfolio_html}
      </div>
    </section>

    <section class="section section--alt" id="credits" aria-labelledby="credits-title" tabindex="-1">
      <div class="container">
        <div class="section-heading" data-reveal>
          <div><p class="eyebrow">02 / Collaborations</p><h2 class="section-title" id="credits-title">The company<br />I keep.</h2></div>
          <p class="section-intro">Artists, ensembles, and productions I’ve worked with across live and studio settings.</p>
        </div>
        <ul class="credits-list" aria-label="Artists, ensembles and productions" data-reveal-group>{artist_html}</ul>
        <section class="studio-credits" id="studio-credits" aria-labelledby="studio-credits-title" tabindex="-1">
          <div class="broadcast-heading"><p class="eyebrow">On record</p><h3 id="studio-credits-title">Recording, mixing &amp; mastering</h3></div>
          <p class="section-intro">Songs and albums. My recording, mixing and mastering credits, by artist.</p>
          {studio_groups_html(compact=True)}
          <a class="text-link" href="/studio-credits/">Browse all studio credits <span aria-hidden="true">↗</span></a>
        </section>
        <section class="broadcast" id="tv" aria-labelledby="broadcast-title" tabindex="-1">
          <div class="broadcast-heading"><p class="eyebrow">On air</p><h3 id="broadcast-title">Television &amp; productions</h3></div>
          <ul class="broadcast-list" data-reveal-group>{tv_html}
            <li class="broadcast-row"><span class="tv-channel">UN Women</span><h4>Advocacy events &amp; productions</h4><span class="broadcast-format">Production collaboration</span></li>
          </ul>
        </section>
      </div>
    </section>

    <section class="section" id="about" aria-labelledby="about-title" tabindex="-1">
      <div class="container">
        <div class="about-grid" data-reveal-group>
          <div class="about-copy" data-reveal>
            <p class="eyebrow">03 / The engineer</p>
            <h2 class="section-title" id="about-title">A working life<br />in sound.</h2>
            <p class="lead">I’m Jean-Pierre Boutros, an international sound engineer based in Lebanon, working with artists, musicians, and production teams worldwide.</p>
            <p>My work moves between the stage, the studio, and the broadcast desk: live sound, front-of-house and monitor mixing, concerts and festivals, recording, studio mixing, mastering, and audio system integration. I bring the same attention to each: understanding the performance and shaping the sound around it.</p>
            <p>I founded StudioJPB in 2008. Alongside engineering and studio integration, I build audio software through <a href="/audio-software-developer/">Zynforge Audio</a>, turning everyday production challenges into practical tools.</p>
            <a class="text-link" href="{e(profile_url)}" download="Jean-Pierre-Boutros-Profile.pdf" aria-label="Download Jean-Pierre Boutros’s professional profile (PDF, 1 page, {profile_size})">Download profile (PDF) <span aria-hidden="true">↓</span></a>
          </div>
          <figure class="about-photo" data-reveal>
            {image("about-portrait.jpg", "Jean-Pierre Boutros, sound engineer and founder of StudioJPB", sizes="(max-width: 760px) 100vw, 40vw")}
            <figcaption>Jean-Pierre Boutros <span>Sound engineer · Founder, StudioJPB &amp; Zynforge Audio</span></figcaption>
          </figure>
        </div>
        <div class="expertise">
          <h3>Areas of practice</h3>
          <ul class="skills" data-reveal-group>{''.join(f'<li><a href="/{slug}/">{e(skill)}</a></li>' for skill, slug in [('Live sound & FOH', 'live-sound-engineer'), ('Monitor engineering', 'live-sound-engineer'), ('Broadcast sound', 'broadcast-audio-engineer'), ('Recording & tracking', 'recording-engineer'), ('Mixing & mastering', 'mixing-mastering'), ('Audio system integration', 'studio-system-integration')])}<li>Sound design &amp; post-production</li></ul>
        </div>
        <p class="expertise-more"><a class="text-link" href="/services/">Explore all engineering services <span aria-hidden="true">↗</span></a></p>
        {faq_html(HOME_FAQ, "About the engineer and international projects")}
      </div>
    </section>

    <section class="section section--alt" id="zynforge" aria-labelledby="zynforge-title" tabindex="-1">
      <div class="container">
        <div class="section-heading" data-reveal>
          <div><p class="eyebrow">04 / Tools of the trade</p><h2 class="section-title" id="zynforge-title">Zynforge Audio<span class="heading-count"> ↗</span></h2></div>
          <p class="section-intro">The tools I build come from the work I do. Zynforge Audio brings that experience to software for the stage and studio.</p>
        </div>
        <div class="product-grid" data-reveal-group>{zyn_html}</div>
        <a class="text-link product-enquiry" href="mailto:jp@jeanpierreboutros.com?subject=Zynforge%20Audio%20enquiry">Ask me about Zynforge <span aria-hidden="true">↗</span></a>
      </div>
    </section>

    <section class="section" id="gallery" aria-labelledby="gallery-title" tabindex="-1">
      <div class="container">
        <div class="section-heading" data-reveal>
          <div><p class="eyebrow">05 / The contact sheet</p><h2 class="section-title" id="gallery-title">From my side<br />of the stage.</h2></div>
          <p class="section-intro">The desk. The room. The moments between. A closer look at the working side of a performance.</p>
        </div>
        <div class="gallery-grid" id="gallery-grid" data-reveal-group>{''.join(gallery_items)}</div>
        <button class="text-link gallery-more" type="button" aria-controls="gallery-grid" aria-expanded="false" hidden>View all {len(gallery)} photographs <span aria-hidden="true">↗</span></button>
      </div>
    </section>

    <section class="section section--contact" id="contact" aria-labelledby="contact-title" tabindex="-1">
      <div class="container contact-grid">
        <div data-reveal><p class="eyebrow">06 / Next on the desk</p><h2 class="section-title" id="contact-title">Tell me about<br />your production<span class="name-stop">.</span></h2><p class="section-intro">For a concert, a recording, a broadcast, or a studio system, tell me what you’re working on.</p><p class="contact-location">{e(AVAILABILITY)} <a href="/international-projects/">International project information</a></p></div>
        <div class="contact-details">
          <a href="mailto:jp@jeanpierreboutros.com" class="contact-link"><span><span class="contact-tag">Email</span>jp@jeanpierreboutros.com</span><span aria-hidden="true">↗</span></a>
          <a href="https://wa.me/9613883863" target="_blank" rel="noopener noreferrer" class="contact-link"><span><span class="contact-tag">WhatsApp</span>+961 3 883 863</span><span aria-hidden="true">↗</span><span class="sr-only"> (opens in a new tab)</span></a>
          <a href="{e(profile_url)}" download="Jean-Pierre-Boutros-Profile.pdf" class="contact-link"><span><span class="contact-tag">Professional profile</span>Download PDF · 1 page · {profile_size}</span><span aria-hidden="true">↓</span></a>
          <div class="social"><a href="https://www.instagram.com/jp.boutros" target="_blank" rel="noopener noreferrer">Instagram<span class="sr-only"> (opens in a new tab)</span></a><a href="https://www.facebook.com/jean.p.boutros" target="_blank" rel="noopener noreferrer">Facebook<span class="sr-only"> (opens in a new tab)</span></a><a href="https://x.com/JPbboutros" target="_blank" rel="noopener noreferrer">X<span class="sr-only"> (@JPbboutros; opens in a new tab)</span></a><a href="https://www.linkedin.com/in/jeanpierreboutros/" target="_blank" rel="noopener noreferrer">LinkedIn<span class="sr-only"> (opens in a new tab)</span></a></div>
        </div>
      </div>
    </section>
  </main>
  {site_links()}
  <footer class="footer container">
    <a class="footer-brand" href="#top"><img src="{asset_url('jpb-monogram.png')}" alt="" width="27" height="32" />Jean-Pierre Boutros</a>
    <span>© {date.today().year} · Sound engineer · Lebanon</span><a href="#privacy-details" class="privacy-link">Privacy &amp; analytics</a><a class="back-top" href="#top">Back to top <span aria-hidden="true">↑</span></a>
  </footer>
  {measurement_markup()}

  <button class="motion-toggle" id="motionToggle" type="button" aria-label="Pause animations" hidden>
    <span class="motion-icon" aria-hidden="true">Ⅱ</span><span class="motion-label">Pause motion</span>
  </button>

  <dialog class="lightbox" id="lightbox" aria-labelledby="lightbox-title" aria-describedby="lightbox-caption">
    <h2 class="sr-only" id="lightbox-title">Production gallery</h2>
    <button type="button" class="dialog-close" data-close aria-label="Close photograph">✕</button>
    <button type="button" class="lightbox-prev" aria-label="Previous photograph">‹</button>
    <figure><img class="lightbox-img" alt="" hidden /><figcaption><span id="lightbox-caption"></span><span id="lightbox-count" role="status" aria-live="polite" aria-atomic="true"></span></figcaption></figure>
    <button type="button" class="lightbox-next" aria-label="Next photograph">›</button>
  </dialog>
  <script type="application/json" id="gallery-data">{json_text(gallery_data)}</script>
</body>
</html>
'''

(OUT / "index.html").write_text(INDEX, encoding="utf-8")
print(f"index.html written: {len(artists)} artist credits, {len(gallery)} gallery photographs")

search_paths = render_search_pages({
    "home": INDEX, "image": image, "projects": projects,
    "project_order": card_order, "project_years": project_years,
    "project_dates": project_dates,
    "articles": project_articles, "cards": project_cards, "gallery": gallery,
    "sources": gallery_sources, "gallery_data": gallery_data, "new_nancy_event_images": new_nancy_event_images,
})
print(f"Search pages written: {len(search_paths)} canonical pages, including the homepage")
