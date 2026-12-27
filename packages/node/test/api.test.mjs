import assert from "node:assert/strict";
import { test } from "node:test";
import {
  getAllCommunes,
  getAllDairas,
  getCommune,
  getCommunes,
  getCommunesByDaira,
  getCommunesByPostalCode,
  getDaira,
  getDairas,
  getDistanceKm,
  getMapSvg,
  getNearestCommune,
  getPostalCode,
  getWilaya,
  getWilayaByCommune,
  getWilayaByPhoneCode,
  getWilayaSvgPath,
  getWilayas,
  getWilayasByPhoneCode,
  getWilayasByRegion,
  REGIONS,
  search,
  toCommuneDropdownOptions,
  toDairaDropdownOptions,
  toDropdownOptions,
  WILAYA_SVG_PATHS,
} from "../dist/esm/index.js";
import { getMapSvg as getMapSvgSubpath } from "../dist/esm/map.js";

test("lookup by code, name, and aliases", () => {
  assert.equal(getWilaya(16)?.name_fr, "Alger");
  assert.equal(getWilaya("16")?.name_ar, "الجزائر");
  assert.equal(getWilaya("Warqla")?.code, "30");
  assert.equal(getWilaya("تيارت")?.code, "14");
  assert.equal(getWilaya("invalid"), null);

  // Clean Arabic spelling fixes (ي instead of ى)
  assert.equal(getWilaya("03")?.name_ar, "الأغواط");
  assert.equal(getWilaya("04")?.name_ar, "أم البواقي");
  assert.equal(getWilaya("15")?.name_ar, "تيزي وزو");
  assert.equal(getWilaya("22")?.name_ar, "سيدي بلعباس");
  assert.equal(getWilaya("39")?.name_ar, "الوادي");
  assert.equal(getCommune("1604")?.name_fr, "Mohamed Belouizdad");
  assert.equal(getCommune("2427")?.name_fr, "Houari Boumediene");
  assert.equal(getDaira("2427")?.name_fr, "Houari Boumediene");

  // Curated aliases & disambiguated phonetic collisions
  assert.equal(getWilaya("Algiers")?.code, "16");
  assert.equal(getWilaya("الجزائر العاصمة")?.code, "16");
  assert.equal(getWilaya("Dzayer")?.code, "16");
  assert.equal(getWilaya("Tamanrasset")?.code, "11");
  assert.equal(getWilaya("تمنراست")?.code, "11");
  assert.equal(getWilaya("Tipasa")?.code, "42");
  assert.equal(getWilaya("Tebesa")?.code, "12");
  assert.equal(getWilaya("وادي سوف")?.code, "39");
  assert.equal(getWilaya("Bgayet")?.code, "06");
  assert.equal(getWilaya("BBA")?.code, "34");
  assert.equal(getWilaya("SBA")?.code, "22");
  assert.equal(getWilaya("عين صالح")?.code, "53");
});

test("eras and era-accurate counts", () => {
  assert.equal(getWilaya(59)?.is_new_wilaya, true);
  assert.equal(getWilaya(59, 58), null);
  assert.equal(getWilayas(58).length, 58);
  assert.equal(getWilayas(48).length, 48);
  assert.equal(getWilayas(69).length, 69);
  assert.throws(() => getWilaya(1, 50));

  // Era-aware counts must match actual getCommunes / getDairas length
  const laghouat69 = getWilaya("03", 69);
  const laghouat58 = getWilaya("03", 58);
  assert.equal(laghouat69?.communes_count, 12);
  assert.equal(laghouat58?.communes_count, 24);
  assert.equal(laghouat58?.dairas_count, 10);
  assert.equal(laghouat58?.communes_count, getCommunes("03", 58).length);
  assert.equal(laghouat58?.dairas_count, getDairas("03", 58).length);

  const adrar48 = getWilaya("01", 48);
  assert.equal(adrar48?.communes_count, 28);
  assert.equal(adrar48?.communes_count, getCommunes("01", 48).length);

  for (const era of [48, 58, 69]) {
    const total = getWilayas(era).reduce((acc, w) => acc + w.communes_count, 0);
    assert.equal(total, 1541);
  }
});

test("regions classification and filtering", () => {
  assert.deepEqual(REGIONS, ["north", "highlands", "south"]);
  assert.equal(getWilaya("16")?.region, "north");
  assert.equal(getWilaya("59")?.region, "highlands");
  assert.equal(getWilaya("11")?.region, "south");

  assert.equal(getWilayasByRegion("north").length, 25);
  assert.equal(getWilayasByRegion("highlands").length, 25);
  assert.equal(getWilayasByRegion("south").length, 19);
  assert.equal(getWilayasByRegion("highlands", 58).length, 14);
  assert.equal(getWilayasByRegion("south", 48).length, 9);
  assert.throws(() => getWilayasByRegion("invalid"));
});

test("official commune and daira coverage", () => {
  assert.equal(getCommunes("16").length, 57);
  assert.equal(getDairas("16").length, 0);
  assert.equal(getCommune("1601")?.daira_code, null);
  assert.equal(getCommunes("59").length, 12);
  assert.equal(getCommune("0319")?.name_fr, "Aflou");
  assert.equal(getCommune("0319")?.wilaya_code_58, "03");
  assert.equal(getWilayas().flatMap((w) => getCommunes(w.code)).length, 1541);
});

test("daira lookup and relations", () => {
  const daira = getDaira("0301");
  assert.ok(daira);
  assert.equal(daira.wilaya_code, "03");
  assert.equal(daira.name_ar, "الأغواط");

  const communes = getCommunesByDaira("0301");
  assert.ok(communes.length > 0);
  assert.equal(communes[0]?.daira_code, "0301");

  assert.equal(getAllDairas().length, 538);
  assert.equal(getAllCommunes().length, 1541);
});

test("phone code and commune parent lookups", () => {
  const alger = getWilayaByPhoneCode("021");
  assert.equal(alger?.code, "16");
  const algerShort = getWilayaByPhoneCode("21");
  assert.equal(algerShort?.code, "16");

  const blidaArea = getWilayasByPhoneCode("025");
  assert.ok(blidaArea.some((w) => w.code === "09"));
  assert.ok(blidaArea.some((w) => w.code === "26"));

  const aflouWilaya69 = getWilayaByCommune("0319", 69);
  assert.equal(aflouWilaya69?.code, "59");
  assert.equal(aflouWilaya69?.communes_count, 12);

  const aflouWilaya58 = getWilayaByCommune("0319", 58);
  assert.equal(aflouWilaya58?.code, "03");
  assert.equal(aflouWilaya58?.communes_count, 24);

  assert.equal(getCommune("0919")?.daira_code, "0926");
  assert.equal(getCommune("3532")?.daira_code, "3502");
  assert.equal(getCommune("3533")?.daira_code, "3502");
});

test("cross-script, alias, and numeric search", () => {
  assert.equal(search("Tiaret").wilayas[0]?.item.code, "14");
  assert.equal(search("تيارت").wilayas[0]?.item.code, "14");
  assert.equal(search("Ouargla").wilayas[0]?.item.code, "30");
  assert.equal(search("Warqla", { limit: 1 }).wilayas.length, 1);
  assert.equal(search("").wilayas.length, 0);

  // Illizi unified across wilaya/daira/commune + Arabizi
  assert.equal(getWilaya("إليزي")?.code, "33");
  assert.equal(search("إليزي").wilayas[0]?.item.code, "33");
  assert.equal(search("إليزي").communes[0]?.item.code, "3301");
  // Without the hamza its first letters look like the article "ال", which must stay
  assert.equal(getWilaya("اليزي")?.code, "33");
  assert.deepEqual(search("اليزي").wilayas.map((m) => m.item.code), ["33"]);
  assert.equal(search("اليزي").dairas[0]?.item.code, "3301");
  assert.equal(search("اليزي").communes[0]?.item.code, "3301");
  assert.equal(getWilaya("za"), null);
  assert.equal(getWilaya("Esse"), null);
  assert.equal(search("عين صالح").wilayas[0]?.item.code, "53");
  assert.equal(search("عين صالح").communes[0]?.item.code, "5301");
  assert.equal(search("Algiers").wilayas[0]?.item.code, "16");
  assert.equal(search("تمنراست").wilayas[0]?.item.code, "11");
  assert.equal(search("3in defla").wilayas[0]?.item.code, "44");
  assert.equal(search("war9la").wilayas[0]?.item.code, "30");
  assert.equal(search("5nchela").wilayas[0]?.item.code, "40");

  // Numeric code search (wilaya, phone, ONS commune/daira, postal)
  assert.equal(search("16").wilayas[0]?.item.code, "16");
  assert.equal(search("021").wilayas[0]?.item.code, "16");
  assert.equal(search("0319").communes[0]?.item.code, "0319");
  assert.equal(search("16000").communes[0]?.item.code, "1601");
});

test("dropdowns (wilayas, dairas, communes)", () => {
  assert.deepEqual(toDropdownOptions("fr")[0], { value: "01", label: "Adrar" });
  assert.equal(toDropdownOptions().length, 69);
  assert.equal(toDropdownOptions("ar", 58).length, 58);

  assert.equal(toDairaDropdownOptions("03", "ar", 69).length, 5);
  assert.equal(toDairaDropdownOptions("03", "ar", 58).length, 10);
  assert.equal(toCommuneDropdownOptions("59", "fr").length, 12);
  assert.equal(toCommuneDropdownOptions("03", "fr", 58).length, 24);
});

test("postal codes, reverse postal lookup, and spatial helpers", () => {
  assert.equal(getPostalCode("Alger Centre"), "16000");
  assert.equal(getPostalCode("وهران"), "31000");
  // Invalid wilayaCode filter must return null rather than ignoring the filter
  assert.equal(getPostalCode("Alger Centre", "invalid"), null);
  assert.equal(getPostalCode("Aflou", "03", 58), getCommune("0319")?.post_code);
  assert.equal(getPostalCode("Aflou", "03", 69), null);

  assert.equal(getCommunesByPostalCode("16000")[0]?.code, "1601");
  assert.equal(getCommunesByPostalCode("05041").length, 2);
  assert.deepEqual(getCommunesByPostalCode("invalid"), []);

  const c = getCommune("1601");
  assert.equal(c?.post_code, "16000");
  assert.ok(typeof c?.latitude === "number" && c.latitude > 35);
  assert.ok(typeof c?.longitude === "number" && c.longitude > 2);

  // Haversine distance (Alger Centre -> Oran ~350 km)
  const dist = getDistanceKm("1601", "3101");
  assert.ok(dist !== null && dist > 330 && dist < 370);
  assert.equal(getDistanceKm("1601", "1601"), 0);
  assert.equal(getDistanceKm("9999", "1601"), null);

  // Nearest commune
  const nearAlger = getNearestCommune(36.7753, 3.0602);
  assert.equal(nearAlger?.wilaya.code, "16");
  assert.ok(nearAlger !== null && nearAlger.distance_km < 5);

  const nearAflou69 = getNearestCommune(34.1128, 2.1022, 69);
  const nearAflou58 = getNearestCommune(34.1128, 2.1022, 58);
  assert.equal(nearAflou69?.commune.code, "0319");
  assert.equal(nearAflou69?.wilaya.code, "59");
  assert.equal(nearAflou58?.wilaya.code, "03");
  assert.throws(() => getNearestCommune(95, 3));
});

test("svg map, merged historical boundaries, and XML escaping", () => {
  assert.equal(Object.keys(WILAYA_SVG_PATHS).length, 69);
  assert.ok(getWilayaSvgPath("16")?.startsWith("M"));
  assert.ok(getWilayaSvgPath(16)?.startsWith("M"));
  assert.equal(getWilayaSvgPath("99"), null);
  assert.equal(getWilayaSvgPath("59", 58), null);

  // Historical parent paths are topologically merged (not shrunk era-69 cutouts)
  assert.notEqual(getWilayaSvgPath("03", 58), getWilayaSvgPath("03", 69));
  assert.notEqual(getWilayaSvgPath("01", 48), getWilayaSvgPath("01", 58));
  assert.equal(getWilayaSvgPath("16", 48), getWilayaSvgPath("16", 69));

  const svg69 = getMapSvg();
  assert.equal(svg69, getMapSvgSubpath());
  assert.ok(svg69.includes('id="algeria-map"'));
  assert.ok(svg69.includes('id="wilaya-16"'));
  assert.ok(svg69.includes('id="wilaya-69"'));
  assert.equal((svg69.match(/<path /g) || []).length, 69);

  const svg58 = getMapSvg({ era: 58 });
  assert.equal((svg58.match(/<path /g) || []).length, 58);
  assert.ok(!svg58.includes('id="wilaya-59"'));
  assert.ok(svg58.includes("58 Wilayas SVG Map"));
  assert.ok(svg58.includes('id="wilaya-03"') && svg58.includes('data-communes="24"'));

  const svg48 = getMapSvg({ era: 48 });
  assert.equal((svg48.match(/<path /g) || []).length, 48);
  assert.ok(!svg48.includes('id="wilaya-49"'));
  assert.ok(svg48.includes("48 Wilayas SVG Map"));

  const customSvg = getMapSvg({ className: "custom-wilaya", width: 800, height: 600, includeStyles: false });
  assert.ok(customSvg.includes('class="custom-wilaya"'));
  assert.ok(customSvg.includes('width="800"'));
  assert.ok(!customSvg.includes("<style>"));

  // XML escaping & CSS selector sanitization
  const escaped = getMapSvg({ id: 'map"><script>', className: "dz { bad }" });
  assert.ok(!escaped.includes("<script>"));
  assert.ok(escaped.includes('id="map&quot;&gt;&lt;script&gt;"'));
  assert.ok(escaped.includes('class="dzbad"'));
});
