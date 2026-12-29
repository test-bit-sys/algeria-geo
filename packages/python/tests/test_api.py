import pytest

import algeria_geo as geo


def test_lookup_by_code_name_and_aliases():
    assert geo.get_wilaya(16).name_fr == "Alger"
    assert geo.get_wilaya("16").name_ar == "الجزائر"
    assert geo.get_wilaya("05").name_en == "Batna"
    assert geo.get_wilaya("Warqla").code == "30"
    assert geo.get_wilaya("تيارت").code == "14"
    assert geo.get_wilaya("unknown_nonexistent") is None

    # Clean Arabic spelling fixes (ي instead of ى)
    assert geo.get_wilaya("03").name_ar == "الأغواط"
    assert geo.get_wilaya("04").name_ar == "أم البواقي"
    assert geo.get_wilaya("15").name_ar == "تيزي وزو"
    assert geo.get_wilaya("22").name_ar == "سيدي بلعباس"
    assert geo.get_wilaya("39").name_ar == "الوادي"
    assert geo.get_commune("1604").name_fr == "Mohamed Belouizdad"
    assert geo.get_commune("2427").name_fr == "Houari Boumediene"
    assert geo.get_daira("2427").name_fr == "Houari Boumediene"

    # Curated aliases & disambiguated phonetic collisions
    assert geo.get_wilaya("Algiers").code == "16"
    assert geo.get_wilaya("الجزائر العاصمة").code == "16"
    assert geo.get_wilaya("Dzayer").code == "16"
    assert geo.get_wilaya("Tamanrasset").code == "11"
    assert geo.get_wilaya("تمنراست").code == "11"
    assert geo.get_wilaya("Tipasa").code == "42"
    assert geo.get_wilaya("Tebesa").code == "12"
    assert geo.get_wilaya("وادي سوف").code == "39"
    assert geo.get_wilaya("Bgayet").code == "06"
    assert geo.get_wilaya("BBA").code == "34"
    assert geo.get_wilaya("SBA").code == "22"
    assert geo.get_wilaya("عين صالح").code == "53"


def test_eras_and_era_accurate_counts():
    assert geo.get_wilaya(59).is_new_wilaya
    assert geo.get_wilaya(59, era=58) is None
    assert geo.get_wilaya(49, era=48) is None
    assert len(geo.get_wilayas()) == 69
    assert len(geo.get_wilayas(58)) == 58
    assert len(geo.get_wilayas(48)) == 48
    with pytest.raises(ValueError):
        geo.get_wilaya(1, era=50)

    # Era-aware counts must match actual communes / dairas count
    laghouat_69 = geo.get_wilaya("03", era=69)
    laghouat_58 = geo.get_wilaya("03", era=58)
    assert laghouat_69.communes_count == 12
    assert laghouat_58.communes_count == 24
    assert laghouat_58.dairas_count == 10
    assert laghouat_58.communes_count == len(geo.get_communes("03", era=58))
    assert laghouat_58.dairas_count == len(geo.get_dairas("03", era=58))

    adrar_48 = geo.get_wilaya("01", era=48)
    assert adrar_48.communes_count == 28
    assert adrar_48.communes_count == len(geo.get_communes("01", era=48))

    for era in (48, 58, 69):
        assert sum(w.communes_count for w in geo.get_wilayas(era)) == 1541


def test_regions_classification_and_filtering():
    assert geo.REGIONS == ("north", "highlands", "south")
    assert geo.get_wilaya("16").region == "north"
    assert geo.get_wilaya("59").region == "highlands"
    assert geo.get_wilaya("11").region == "south"
    assert geo.get_wilaya("16").to_dict()["region"] == "north"

    assert len(geo.get_wilayas_by_region("north")) == 25
    assert len(geo.get_wilayas_by_region("highlands")) == 25
    assert len(geo.get_wilayas_by_region("south")) == 19
    assert len(geo.get_wilayas_by_region("highlands", era=58)) == 14
    assert len(geo.get_wilayas_by_region("south", era=48)) == 9
    with pytest.raises(ValueError):
        geo.get_wilayas_by_region("invalid")


def test_official_commune_and_daira_coverage():
    assert len(geo.get_communes("16")) == 57
    assert geo.get_dairas("16") == []
    assert geo.get_commune("1601").daira_code is None
    assert len(geo.get_communes("59")) == 12
    assert geo.get_commune("0319").name_fr == "Aflou"
    assert geo.get_commune("0319").wilaya_code_58 == "03"
    assert sum(len(geo.get_communes(w.code)) for w in geo.get_wilayas()) == 1541


def test_daira_lookup_and_relations():
    daira = geo.get_daira("0301")
    assert daira is not None
    assert daira.code == "0301"
    assert daira.wilaya_code == "03"
    assert daira.name_ar == "الأغواط"

    communes = geo.get_communes_by_daira("0301")
    assert len(communes) > 0
    assert communes[0].daira_code == "0301"

    assert len(geo.get_all_dairas()) == 538
    assert len(geo.get_all_communes()) == 1541


def test_phone_code_and_commune_parent():
    alger = geo.get_wilaya_by_phone_code("021")
    assert alger is not None
    assert alger.code == "16"
    assert geo.get_wilaya_by_phone_code("21").code == "16"

    blida_area = geo.get_wilayas_by_phone_code("025")
    assert any(w.code == "09" for w in blida_area)
    assert any(w.code == "26" for w in blida_area)

    aflou_w69 = geo.get_wilaya_by_commune("0319", era=69)
    assert aflou_w69 is not None
    assert aflou_w69.code == "59"
    assert aflou_w69.communes_count == 12

    aflou_w58 = geo.get_wilaya_by_commune("0319", era=58)
    assert aflou_w58 is not None
    assert aflou_w58.code == "03"
    assert aflou_w58.communes_count == 24

    assert geo.get_commune("0919").daira_code == "0926"
    assert geo.get_commune("3532").daira_code == "3502"
    assert geo.get_commune("3533").daira_code == "3502"


def test_serialization():
    w = geo.get_wilaya(16)
    d = w.to_dict()
    assert d["code"] == "16"
    assert d["name_fr"] == "Alger"
    assert d["dairas_count"] == 0

    c = geo.get_commune("1601")
    cd = c.to_dict()
    assert cd["code"] == "1601"
    assert cd["wilaya_code"] == "16"


def test_search_cross_script_aliases_and_numeric():
    tiaret = geo.search("Tiaret")
    assert tiaret.wilayas[0].item.code == "14"
    assert geo.search("تيارت").wilayas[0].item.code == "14"
    assert geo.search("Ouargla").wilayas[0].item.code == "30"
    assert geo.search("Warqla").wilayas[0].item.code == "30"
    assert geo.search("").wilayas == ()
    assert tiaret.best is not None
    assert tiaret.to_dict()["query"] == "Tiaret"

    # Illizi unified across wilaya/daira/commune + Arabizi
    assert geo.get_wilaya("إليزي").code == "33"
    assert geo.search("إليزي").wilayas[0].item.code == "33"
    assert geo.search("إليزي").communes[0].item.code == "3301"
    # Without the hamza its first letters look like the article "ال", which must stay
    assert geo.get_wilaya("اليزي").code == "33"
    assert [m.item.code for m in geo.search("اليزي").wilayas] == ["33"]
    assert geo.search("اليزي").dairas[0].item.code == "3301"
    assert geo.search("اليزي").communes[0].item.code == "3301"
    assert geo.get_wilaya("za") is None
    assert geo.get_wilaya("Esse") is None
    assert geo.search("عين صالح").wilayas[0].item.code == "53"
    assert geo.search("عين صالح").communes[0].item.code == "5301"
    assert geo.search("Algiers").wilayas[0].item.code == "16"
    assert geo.search("تمنراست").wilayas[0].item.code == "11"
    assert geo.search("3in defla").wilayas[0].item.code == "44"
    assert geo.search("war9la").wilayas[0].item.code == "30"
    assert geo.search("5nchela").wilayas[0].item.code == "40"

    # Numeric code search
    assert geo.search("16").wilayas[0].item.code == "16"
    assert geo.search("021").wilayas[0].item.code == "16"
    assert geo.search("0319").communes[0].item.code == "0319"
    assert geo.search("16000").communes[0].item.code == "1601"


def test_dropdowns():
    opts = geo.to_dropdown_options("fr")
    assert opts[0] == {"value": "01", "label": "Adrar"}
    assert len(opts) == 69
    assert len(geo.to_dropdown_options("ar", era=58)) == 58

    assert len(geo.to_daira_dropdown_options("03", "ar", era=69)) == 5
    assert len(geo.to_daira_dropdown_options("03", "ar", era=58)) == 10
    assert len(geo.to_commune_dropdown_options("59", "fr")) == 12
    assert len(geo.to_commune_dropdown_options("03", "fr", era=58)) == 24


def test_postal_codes_and_spatial_helpers():
    assert geo.get_postal_code("Alger Centre") == "16000"
    assert geo.get_postal_code("وهران") == "31000"
    assert geo.get_postal_code("Alger Centre", "invalid") is None
    assert geo.get_postal_code("Aflou", "03", era=58) == geo.get_commune("0319").post_code
    assert geo.get_postal_code("Aflou", "03", era=69) is None

    assert geo.get_communes_by_postal_code("16000")[0].code == "1601"
    assert len(geo.get_communes_by_postal_code("05041")) == 2
    assert geo.get_communes_by_postal_code("invalid") == []

    c = geo.get_commune("1601")
    assert c.post_code == "16000"
    assert isinstance(c.latitude, float) and c.latitude > 35
    assert isinstance(c.longitude, float) and c.longitude > 2

    # Haversine distance
    dist = geo.get_distance_km("1601", "3101")
    assert dist is not None and 330 < dist < 370
    assert geo.get_distance_km("1601", "1601") == 0.0
    assert geo.get_distance_km("9999", "1601") is None

    # Nearest commune
    near_alger = geo.get_nearest_commune(36.7753, 3.0602)
    assert near_alger is not None
    assert near_alger.wilaya.code == "16"
    assert near_alger.distance_km < 5
    assert near_alger.to_dict()["wilaya"]["code"] == "16"

    near_aflou_69 = geo.get_nearest_commune(34.1128, 2.1022, era=69)
    near_aflou_58 = geo.get_nearest_commune(34.1128, 2.1022, era=58)
    assert near_aflou_69.commune.code == "0319"
    assert near_aflou_69.wilaya.code == "59"
    assert near_aflou_58.wilaya.code == "03"

    with pytest.raises(ValueError):
        geo.get_nearest_commune(95, 3)


def test_svg_map_merged_eras_and_escaping():
    assert len(geo.WILAYA_SVG_PATHS) == 69
    assert geo.get_wilaya_svg_path(16).startswith("M")
    assert geo.get_wilaya_svg_path("16").startswith("M")
    assert geo.get_wilaya_svg_path("99") is None
    assert geo.get_wilaya_svg_path("59", era=58) is None

    # Historical parent paths are topologically merged
    assert geo.get_wilaya_svg_path("03", era=58) != geo.get_wilaya_svg_path("03", era=69)
    assert geo.get_wilaya_svg_path("01", era=48) != geo.get_wilaya_svg_path("01", era=58)
    assert geo.get_wilaya_svg_path("16", era=48) == geo.get_wilaya_svg_path("16", era=69)

    svg69 = geo.get_map_svg()
    assert 'id="algeria-map"' in svg69
    assert 'id="wilaya-16"' in svg69
    assert 'id="wilaya-69"' in svg69
    assert svg69.count("<path ") == 69

    svg58 = geo.get_map_svg(era=58)
    assert svg58.count("<path ") == 58
    assert 'id="wilaya-59"' not in svg58
    assert "58 Wilayas SVG Map" in svg58
    assert 'id="wilaya-03"' in svg58 and 'data-communes="24"' in svg58

    svg48 = geo.get_map_svg(era=48)
    assert svg48.count("<path ") == 48
    assert 'id="wilaya-49"' not in svg48
    assert "48 Wilayas SVG Map" in svg48

    custom = geo.get_map_svg(class_name="dz-path", width=800, height=600, include_styles=False)
    assert 'class="dz-path"' in custom
    assert 'width="800"' in custom
    assert "<style>" not in custom

    # XML escaping & CSS selector sanitization
    escaped = geo.get_map_svg(svg_id='map"><script>', class_name="dz { bad }")
    assert "<script>" not in escaped
    assert 'id="map&quot;&gt;&lt;script&gt;"' in escaped
    assert 'class="dzbad"' in escaped
