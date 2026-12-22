<a id="top"></a>

<p align="right">
  <a href="./README.md">English</a> &nbsp;|&nbsp;
  <strong>العربية</strong> &nbsp;|&nbsp;
  <a href="./README.fr.md">Français</a>
</p>

<div align="center">

  <a href="https://github.com/test-bit-sys/algeria-geo">
    <img src="assets/logo.png" alt="شعار algeria-geo" width="720" style="border-radius: 16px; max-width: 100%; box-shadow: 0 10px 30px rgba(0,0,0,0.3);" />
  </a>

  <br/><br/>

  # 🇩🇿 algeria-geo

  **المكتبة المعيارية الشاملة للتقسيم الإداري والجغرافي للجمهورية الجزائرية بدون أي اعتماديات تشغيل خارجية.**<br/>
  *69 ولاية، 538 دائرة، و1,541 بلدية مع دعم الحقب الإدارية التاريخية (48، 58، 69) والبحث الذكي متعدد اللغات.*

  <br/>

  [![CI](https://github.com/test-bit-sys/algeria-geo/actions/workflows/ci.yml/badge.svg)](https://github.com/test-bit-sys/algeria-geo/actions/workflows/ci.yml)
  [![PyPI](https://img.shields.io/pypi/v/algeria-geo?logo=pypi&color=blue)](https://pypi.org/project/algeria-geo/)
  [![npm](https://img.shields.io/npm/v/algeria-geo?logo=npm&color=red)](https://www.npmjs.com/package/algeria-geo/)
  [![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
  [![Python](https://img.shields.io/badge/python-3.10%2B-3776AB?logo=python&logoColor=white)](https://pypi.org/project/algeria-geo/)
  [![TypeScript](https://img.shields.io/badge/typescript-ready-3178C6?logo=typescript&logoColor=white)](https://www.npmjs.com/package/algeria-geo/)
  [![Runtime Dependencies](https://img.shields.io/badge/runtime%20deps-0-brightgreen.svg)](#المميزات-الرئيسية)
  [![المعاينة التفاعلية](https://img.shields.io/badge/معاينة_مباشرة-أطلس_تفاعلي-10B981?logo=githubpages&logoColor=white)](https://test-bit-sys.github.io/algeria-geo/)
  [![Static REST API](https://img.shields.io/badge/REST_API-v1_JSON-0EA5E9?logo=json&logoColor=white)](https://test-bit-sys.github.io/algeria-geo/api/v1/index.json)

  <br/>

  [![Telegram Channel](https://img.shields.io/badge/Telegram_Channel-Join-2CA5E0?logo=telegram&logoColor=white)](https://t.me/+WeiJNOn1gJkzNzFk)
  [![Telegram](https://img.shields.io/badge/Telegram-@safouanedz1-2CA5E0?logo=telegram&logoColor=white)](https://t.me/safouanedz1)
  [![Discord](https://img.shields.io/badge/Discord-bin4ary-5865F2?logo=discord&logoColor=white)](https://discord.com)

</div>

---

<div dir="rtl">

## جدول المحتويات

- [المميزات الرئيسية](#المميزات-الرئيسية)
- [التغطية الإدارية الرسمية](#التغطية-الإدارية-الرسمية)
- [التثبيت](#التثبيت)
- [أمثلة الاستخدام السريع](#أمثلة-الاستخدام-السريع)
  - [TypeScript / JavaScript](#typescript--javascript)
  - [Python](#python)
- [جدول الواجهة البرمجية (API)](#جدول-الواجهة-البرمجية-api)
- [واجهة REST API مجانية بصيغة JSON (v1)](#واجهة-rest-api-مجانية-بصيغة-json-v1)
- [خريطة SVG تفاعلية و GeoJSON](#خريطة-svg-تفاعلية-و-geojson)
- [الحقب الإدارية التاريخية (48، 58، 69)](#الحقب-الإدارية-التاريخية-48-58-69)
- [توزيعات البيانات الجاهزة (SQL, CSV, JSON)](#توزيعات-البيانات-الجاهزة)
- [مصادر البيانات وحقوق الاستخدام](#مصادر-البيانات-وحقوق-الاستخدام)
- [البناء من المصدر](#البناء-من-المصدر)
- [المساهمة](#المساهمة)
- [الترخيص وحقوق المصادر](#الترخيص-وحقوق-المصادر)

---

## المميزات الرئيسية

- 🇩🇿 **تغطية إدارية شاملة وموثقة**: كافة **الولايات الـ 69** (بما في ذلك التقسيم الإداري لعام 2026: الولايات 59 إلى 69)، **538 دائرة**، و**1,541 بلدية**.
- ⏳ **دعم الحقب الإدارية التاريخية**: استخراج حدود وبلديات الولايات كما كانت في حقبة **48 ولاية** (1984)، **58 ولاية** (2019)، والتقسيم الحالي **69 ولاية** (2026).
- 🔍 **بحث تقريبي ذكي عابر للغات**: معالجة متقدمة لعلامات التشكيل والتنوين، الهمزات، الحركات الصوتية اللاتينية، والنقل الحرفي الصوتي (مثل: `Warqla` = `Ouargla` = `ورقلة`).
- ⚡ **أداء فائق بدون أي اعتماديات خارجية**: تطبيق مبني بالكامل على المكتبات القياسية مع استعلامات فورية في الذاكرة بتعقيد زمني $O(1)$.
- 📦 **تطابق تام بين اللغتين**: توافق كامل للوظائف والنماذج والأداء بين بيئتي **TypeScript** (ESM + CommonJS) و**Python** (مع كامل التلميحات النوعية Typed).
- 🗺️ **خريطة SVG متجهة وتفاعلية و GeoJSON**: خريطة متجهة نقية للولايات الـ 69 مع خصائص دلالية (`data-code`, `data-name-ar`, `data-name-fr`) قابلة للتلوين بـ CSS والتفاعل في React/Vue/HTML ومضلعات GeoJSON.
- 🗄️ **توزيعات جاهزة متعددة الصيغ**: ملفات SQL جاهزة للاستيراد المباشر (PostgreSQL، SQLite، MySQL / MariaDB)، ملفات JSON مصغرة، شجرة هيكلية كاملة، وملفات CSV بترميز UTF-8 مع BOM.

---

## التغطية الإدارية الرسمية

| المستوى الإداري | العدد | المعرفات | اللغات المتوفرة |
|---|:---:|---|---|
| **الولايات** | **69** | `01` – `69` (رمز ONS المكون من خانتين) | العربية، الفرنسية، والنقل اللاتيني ASCII |
| **الدوائر** | **538** | `0101` – `5801` (رمز ONS رباعي) | العربية، الفرنسية، والنقل اللاتيني ASCII |
| **البلديات** | **1,541** | `0101` – `5803` (رمز ONS رباعي) | العربية، الفرنسية، والنقل اللاتيني ASCII |

> [!NOTE]
> تحتفظ ولايات التقسيم الجديد (59–69) برموز ONS الرباعية الأصلية للدوائر والبلديات التابعة لها. الأسماء متوفرة باللغتين العربية (`name_ar`) والفرنسية (`name_fr`). يمثل الحقل `name_en` صيغة بحروف ASCII لاتينية مشتقة من التهجئة الرسمية لتسهيل البحث. الرموز البريدية الرسمية (`post_code`) المكونة من 5 أرقام والإحداثيات الجغرافية (`latitude` و `longitude`) متوفرة ومحققة لكافة البلديات الـ 1,541، مع توفير مؤشرات الهاتف الثابت (`phone_code`) لكافة الولايات الـ 69.

---

## التثبيت

### في بيئة Node.js / TypeScript

```bash
# npm
npm install algeria-geo

# pnpm
pnpm add algeria-geo

# yarn
yarn add algeria-geo

# bun
bun add algeria-geo
```

### في بيئة Python

```bash
# pip
pip install algeria-geo

# uv
uv add algeria-geo

# poetry
poetry add algeria-geo
```

### إكسل وقواعد البيانات (تحميل مباشر بدون برمجة)

للاستخدام الإداري والمكتبي المباشر في برامج **Microsoft Excel** و **Access**:

- 🟢 **[تحميل جدول البلديات المبسط 69 ولاية (algeria_communes_69_simple.xlsx)](https://github.com/test-bit-sys/algeria-geo/raw/main/exports/algeria_communes_69_simple.xlsx)** — **جدول مبسط ومرتب حسب أرقام الولايات من 01 إلى 69** يحتوي على الأعمدة: (`البلدية` | `Commune` | `الرمز البريدي` | `الولاية` | `رقم الولاية`).
- 📊 **[تحميل ملف Excel الشامل (algeria_geo_69_wilayas.xlsx)](https://github.com/test-bit-sys/algeria-geo/raw/main/exports/algeria_geo_69_wilayas.xlsx)** — مصنف إكسل منسق وجاهز يحتوي على 4 أوراق عمل (جدول شامل يجمع الولاية والدائرة والبلدية مع الرمز البريدي والإحداثيات، إضافة إلى أوراق منفصلة للولايات الـ 69، الدوائر الـ 538، والبلديات الـ 1,541).
- 📄 **[تحميل ملف CSV المبسط (algeria_communes_69_simple.csv)](https://github.com/test-bit-sys/algeria-geo/raw/main/exports/algeria_communes_69_simple.csv)** — ملف CSV خفيف ومبسط بترميز UTF-8 مع BOM يفتح مباشرة في Excel.
- 📄 **[تحميل ملف CSV الشامل (algeria_complete.csv)](https://github.com/test-bit-sys/algeria-geo/raw/main/exports/algeria_complete.csv)** — ملف CSV شامل بترميز UTF-8 مع BOM يفتح مباشرة في برنامج Excel دون مشاكل في تشفير الحروف العربية.

---

## أمثلة الاستخدام السريع

### TypeScript / JavaScript

تعمل المكتبة بسلاسة في Node.js، Bun، Deno، Next.js، Nuxt، Vite، والمتصفحات:

```ts
import {
  getWilaya,
  getDaira,
  getCommune,
  getCommunes,
  getWilayaByPhoneCode,
  getWilayaByCommune,
  search,
  toDropdownOptions,
} from "algeria-geo";

// 1. الاستعلام المباشر عن ولاية برمزها أو اسمها
const alger = getWilaya(16); // يقبل الرقم 16 أو "16" أو "Alger" أو "الجزائر"
console.log(alger?.name_ar); // "الجزائر"
console.log(alger?.communes_count); // 57

// 2. الاستعلام عن الدوائر والبلديات
const daira = getDaira("0301");
console.log(daira?.name_ar); // "الأغواط"

const commune = getCommune("0319");
console.log(commune?.name_ar); // "أفلو"
console.log(commune?.wilaya_code); // "59" (ولاية جديدة ضمن تقسيم 2026)

// 3. الاستعلام العكسي (معرفة الولاية التابعة لها بلدية عبر الحقب التاريخية)
console.log(getWilayaByCommune("0319", 69)?.name_ar); // "أفلو" (في تقسيم 69 ولاية)
console.log(getWilayaByCommune("0319", 58)?.name_ar); // "الأغواط" (في تقسيم 58 ولاية)

// 4. الاستعلام بواسطة رمز الهاتف الثابت
console.log(getWilayaByPhoneCode("021")?.name_ar); // "الجزائر"

// 5. البحث التقريبي الذكي عابر اللغات والعربيزي والرموز
const results = search("Warqla", { limit: 5 });
console.log(results.wilayas[0]?.item.name_ar); // "ورقلة"
console.log(results.wilayas[0]?.score); // 0.8229

// 6. تجهيز خيارات قوائم الاختيار في واجهات الويب (Dropdown Select)
const options = toDropdownOptions("ar");
// [{ value: "01", label: "أدرار" }, { value: "02", label: "الشلف" }, ...]
```

### Python

```python
import algeria_geo as geo

# 1. الاستعلام المباشر بالرقم أو الاسم
alger = geo.get_wilaya(16)  # يقبل int أو str: "16", "Alger", "الجزائر"
print(alger.name_ar)         # "الجزائر"
print(alger.communes_count)  # 57

# 2. الاستعلام عن دائرة وبلدية
daira = geo.get_daira("0301")
print(daira.name_ar)  # "الأغواط"

commune = geo.get_commune("0319")
print(commune.name_ar)       # "أفلو"
print(commune.wilaya_code)   # "59" (أفلو ولاية في تقسيم 69)

# 3. الاستعلام العكسي للولاية التابعة لها بلدية عبر الحقب
print(geo.get_wilaya_by_commune("0319", era=69).name_ar)  # "أفلو"
print(geo.get_wilaya_by_commune("0319", era=58).name_ar)  # "الأغواط"

# 4. الاستعلام بواسطة رمز الهاتف الثابت
print(geo.get_wilaya_by_phone_code("021").name_ar)  # "الجزائر"

# 5. البحث التقريبي الذكي متعدد اللغات
res = geo.search("Ouargla")
print(res.wilayas[0].item.name_ar)  # "ورقلة"
print(res.best.score)               # 1.0

# 6. التحويل إلى قاموس (Dict / JSON) لتطبيقات الويب (FastAPI / Django)
import json
print(json.dumps(commune.to_dict(), ensure_ascii=False))

# 7. تجهيز خيارات القوائم المنسدلة
dropdown = geo.to_dropdown_options(lang="ar")
# [{"value": "01", "label": "أدرار"}, {"value": "02", "label": "الشلف"}, ...]
```

---

## جدول الواجهة البرمجية (API)

| دالة Python | دالة TypeScript | الغرض والوظيفة |
|---|---|---|
| `get_wilaya(id, era=69)` | `getWilaya(id, era = 69)` | جلب ولاية بالرمز الرقمي (`16`، `"16"`) أو بالاسم (عربي / فرنسي / لاتيني) |
| `get_wilayas(era=69)` | `getWilayas(era = 69)` | عرض قائمة الولايات التابعة لحقبة إدارية معينة |
| `get_wilayas_by_region(region, era)` | `getWilayasByRegion(region, era)` | تصفية الولايات حسب الإقليم (`"north"` الشمال، `"highlands"` الهضاب العليا، `"south"` الجنوب) |
| `get_daira(code)` | `getDaira(code)` | جلب دائرة برمزها الرباعي |
| `get_dairas(wilaya_code, era=69)` | `getDairas(wilayaCode, era = 69)` | جلب جميع الدوائر التابعة لولاية محددة |
| `get_all_dairas(era=69)` | `getAllDairas(era = 69)` | عرض جميع دوائر القطر الجزائري في حقبة معينة |
| `get_commune(code)` | `getCommune(code)` | جلب بلدية برمز ONS الرباعي |
| `get_communes(wilaya_code, era=69)`| `getCommunes(wilayaCode, era = 69)`| جلب جميع بلديات ولاية محددة |
| `get_all_communes(era=69)` | `getAllCommunes(era = 69)` | عرض جميع بلديات القطر الجزائري في حقبة معينة |
| `get_communes_by_daira(daira_code)`| `getCommunesByDaira(dairaCode)` | جلب البلديات التابعة لدائرة معينة |
| `get_communes_by_postal_code(post)`| `getCommunesByPostalCode(post)` | بحث عكسي: جلب جميع البلديات المطابقة لرمز بريدي خماسي |
| `get_wilaya_by_commune(code, era=69)`| `getWilayaByCommune(code, era = 69)`| معرفة الولاية التي تنتمي إليها بلدية معينة |
| `get_wilaya_by_phone_code(phone)` | `getWilayaByPhoneCode(phone)` | جلب الولاية الأساسية انطلاقاً من رمز الهاتف الثابت (مثل `"021"`) |
| `get_wilayas_by_phone_code(phone)` | `getWilayasByPhoneCode(phone)` | جلب جميع الولايات المشتركة في رمز هاتف ثابت واحد (مثل `"025"` أو `"029"`) |
| `search(query, lang, limit)` | `search(query, langOrOptions, limit)` | بحث ذكي بالعربية والفرنسية والإنجليزية والعربيزي والرموز الرقمية |
| `get_postal_code(name, wilaya, era)` | `getPostalCode(name, wilaya, era)` | جلب الرمز البريدي لبلدية (مع إمكانية تقييد الولاية والحقبة) |
| `get_distance_km(origin, dest)` | `getDistanceKm(origin, dest)` | حساب المسافة الجغرافية بالكيلومتر (Haversine) بين بلديتين أو إحداثيتين |
| `get_nearest_commune(lat, lon, era)` | `getNearestCommune(lat, lon, era)` | إيجاد أقرب بلدية وولايتها لإحداثيات GPS معينة |
| `to_dropdown_options(lang, era)` | `toDropdownOptions(lang, era)` | تجهيز مصفوفة خيارات الولايات لقوائم الاختيار |
| `to_daira_dropdown_options(w, lang, era)` | `toDairaDropdownOptions(w, lang, era)` | تجهيز مصفوفة خيارات دوائر ولاية محددة |
| `to_commune_dropdown_options(w, lang, era)` | `toCommuneDropdownOptions(w, lang, era)` | تجهيز مصفوفة خيارات بلديات ولاية محددة |
| `get_map_svg(era=69, ...)` | `getMapSvg(options?)` | توليد خريطة SVG متكاملة بحدود دقيقة مدمجة لحقبة 48 أو 58 أو 69 |
| `get_wilaya_svg_path(code, era=69)` | `getWilayaSvgPath(code, era = 69)` | جلب مسار الرسم المتجه (`d`) لولاية معينة في حقبة محددة |
| `WILAYA_SVG_PATHS` | `WILAYA_SVG_PATHS` | قاموس/كائن يربط رمز كل ولاية (تقسيم 69) بمسار الـ SVG الخاص بها |

---

## واجهة REST API مجانية بصيغة JSON (v1)

إذا كنت تطور بـ **Laravel/PHP أو Flutter/Dart أو Go أو C# أو JavaScript** دون تثبيت أي مكتبة، يمكنك استدعاء واجهة JSON الثابتة المجانية مباشرة (مع دعم CORS تلقائي):

- **فهرس الروابط:** [`https://test-bit-sys.github.io/algeria-geo/api/v1/index.json`](https://test-bit-sys.github.io/algeria-geo/api/v1/index.json)

| المسار (Endpoint) | الوصف |
|---|---|
| `GET /api/v1/wilayas.json` | جميع الولايات الـ 69 مع الإقليم (`region`) والعدّادات ورموز الهاتف |
| `GET /api/v1/wilayas/{code}.json` | تفاصيل ولاية واحدة (`01`–`69`) مع دوائرها وبلدياتها |
| `GET /api/v1/dairas.json` | جميع الدوائر الـ 538 مع التسلسل التاريخي |
| `GET /api/v1/communes.json` | جميع البلديات الـ 1,541 مع الرموز البريدية والإحداثيات |
| `GET /api/v1/tree.json` | الشجرة الكاملة (`ولايات ← دوائر ← بلديات`) |
| `GET /api/v1/eras/{48\|58\|69}/wilayas.json` | قائمة الولايات دقيقة حسب حقبة 1984 أو 2019 أو 2026 |
| `GET /api/v1/regions/{north\|highlands\|south}.json` | تصفية الولايات حسب الإقليم الجغرافي (الشمال، الهضاب، الجنوب) |
| `GET /api/v1/maps/algeria-69.simplified.geojson` | ملف GeoJSON خفيف وسريع للويب (`79 KB`) |

---

## خريطة SVG تفاعلية و GeoJSON

تتضمن `algeria-geo` خريطة متجهة دقيقة (بمسقط Web Mercator) تغطي جميع **الولايات الـ 69** بحدود دقيقة وخصائص دلالية غنية لكل مسار (`id="wilaya-XX"` و `data-code="XX"` و `data-name-ar` و `data-name-fr` و `data-phone-code` و `data-communes` إلخ).

### الملفات المصدرية والتوزيعات المتجهة:

توجد الخرائط المصدرية في [`data/maps/`](data/maps/)، كما تُنشر النسخ المبنية والمصغرة والمبسّطة في [صفحة الإصدارات (GitHub Releases)](https://github.com/test-bit-sys/algeria-geo/releases/latest) أو تُولّد محلياً في `dist/maps/` عبر `python scripts/build.py`:

- [`data/maps/algeria-69.svg`](data/maps/algeria-69.svg): خريطة SVG تفاعلية للولايات الـ 69 مع أنماط CSS مدمجة لتأثير التمرير (Hover).
- [`data/maps/algeria-69.geojson`](data/maps/algeria-69.geojson): مضلعات WGS84 (متوافقة مع معيار RFC 7946) لمكتبات Leaflet وMapbox وD3 وQGIS.
- `dist/maps/algeria-{69,58,48}.svg` و `*.min.svg`: خرائط SVG مدمجة الحدود بدقة لكل حقبة تاريخية (48، 58، 69).
- `dist/maps/algeria-69.simplified.geojson`: نسخة GeoJSON مبسّطة وخفيفة لتحميل سريع في الويب.

### الاستخدام في TypeScript / JavaScript

```typescript
import { getMapSvg, getWilayaSvgPath, WILAYA_SVG_PATHS } from "algeria-geo";
// أو الاستيراد المباشر من المسار الفرعي:
// import { getMapSvg } from "algeria-geo/map";

// 1. توليد كود الـ SVG كاملاً (يدعم الحقب: 48، 58، 69)
const svg = getMapSvg({ era: 69 });

// 2. أو جلب مسار ولاية محددة للاستخدام في React / Vue
const algerPath = getWilayaSvgPath(16); // "M5752 253l6-1..."
```

### مثال مكون في React / Next.js

```tsx
import { getWilayas, WILAYA_SVG_PATHS } from "algeria-geo";

export function AlgeriaMap({ onSelect }: { onSelect: (code: string) => void }) {
  const wilayas = getWilayas();

  return (
    <svg viewBox="0 0 10000 9999" width="100%" height="100%">
      {wilayas.map((w) => (
        <path
          key={w.code}
          id={`wilaya-${w.code}`}
          d={WILAYA_SVG_PATHS[w.code]}
          className="fill-slate-200 stroke-white stroke-[1.5] hover:fill-emerald-500 cursor-pointer transition-colors"
          onClick={() => onSelect(w.code)}
        >
          <title>{w.name_ar} - {w.name_fr}</title>
        </path>
      ))}
    </svg>
  );
}
```

### الاستخدام في Python

```python
import algeria_geo as geo

# 1. توليد خريطة SVG مستقلة للتقسيم الحالي (أو 58 أو 48)
svg_map = geo.get_map_svg(era=69)

# 2. جلب مسار ولاية معينة
alger_d = geo.get_wilaya_svg_path(16)
```

---

## الحقب الإدارية التاريخية (48، 58، 69)

مر التقسيم الإداري للجمهورية الجزائرية بثلاث محطات تشريعية كبرى:

```mermaid
flowchart LR
    A["تقسيم 1984 (قانون 84-09)<br/><b>48 ولاية</b>"] --> B["تقسيم 2019 (قانون 19-12)<br/><b>58 ولاية</b>"]
    B --> C["تقسيم 2026<br/><b>69 ولاية</b>"]
```

تحتفظ `algeria-geo` بالنسب الإداري التاريخي كاملاً، بحيث يمكنك عبر تمرير `era=48` أو `era=58` استخراج البيانات بدقة تاريخية:

```python
# في نظام 58 ولاية، كانت بلدية أفلو تابعة لولاية الأغواط (03)
communes_58 = geo.get_communes("03", era=58)

# في النظام الحالي (69 ولاية)، أصبحت أفلو ولاية قائمة بذاتها (59)
communes_69 = geo.get_communes("59", era=69)
```

---

## توزيعات البيانات الجاهزة

تتوفر ملفات التوزيع الجاهزة في [صفحة الإصدارات (GitHub Releases)](https://github.com/test-bit-sys/algeria-geo/releases/latest)، كما يمكن توليدها محلياً في مجلد `dist/` في أي وقت بتشغيل `python scripts/build.py`:

| الملف | الصيغة | الوصف |
|---|:---:|---|
| `dist/wilayas.min.json` | JSON | مصفوفة مصغرة للولايات الـ 69 مع عدد الدوائر والبلديات |
| `dist/dairas.min.json` | JSON | مصفوفة مصغرة للدوائر الـ 538 مع الرموز التاريخية |
| `dist/communes.min.json` | JSON | مصفوفة مصغرة للبلديات الـ 1,541 مع شجرة النسب الإداري |
| `dist/tree.min.json` | JSON | شجرة هرمية متداخلة: ولايات ➔ دوائر ➔ بلديات |
| `dist/csv/*.csv` | CSV | ملفات CSV مهيأة بترميز UTF-8 مع BOM لبرنامج Excel |
| `dist/algeria_geo.sql` | SQL | سكربت DDL وINSERT جاهز لقواعد بيانات PostgreSQL وSQLite |
| `dist/algeria_geo.mysql.sql` | SQL | سكربت مخصص لقواعد بيانات MySQL 8 وMariaDB (`utf8mb4`) |
| `dist/maps/algeria-{69,58,48}.svg` | SVG | خرائط متجهة دقيقة لكل حقبة مع خصائص دلالية (مع نسخ `.min.svg`) |
| `dist/maps/algeria-69.geojson` | GeoJSON | مضلعات WGS84 كاملة الدقة (بالإضافة إلى `algeria-69.simplified.geojson` للويب) |

---

## مصادر البيانات وحقوق الاستخدام

تم جمع والتحقق من الحدود الإدارية، التسميات، الرموز البريدية والإحداثيات في **algeria-geo** من النصوص الرسمية ومصادر البيانات الجغرافية المفتوحة:

1. **التقسيم الإداري والتسميات الرسمية:**
   - منقولة وموثقة مباشرة عن المراسيم والنصوص المنشورة في الجريدة الرسمية للجمهورية الجزائرية الديمقراطية الشعبية، ومستندة في هيكلها التأسيسي إلى [djazairdev/wilayas](https://github.com/djazairdev/wilayas/tree/0b3b6ab2ac1b1569469285d8fe5e7df18666fcdf).
   - بلديات الجزائر العاصمة الـ 57 تخضع لنظام خاص بالمقاطعات الإدارية، لذا فإن قيمة `daira_code` لها مسجلة كـ `null` طبقاً للإحصاء الإداري الرسمي.

2. **الرموز البريدية والإحداثيات الجغرافية (GeoAlgeria):**
   - الرموز البريدية الخماسية وإحداثيات مراكز البلديات مستمدة من مشروع [GeoAlgeria](https://github.com/yasserstudio/geoalgeria) للمطور Yasser Studio، والمرخص بموجب **رخصة MIT**؛ حقوق النشر (c) 2026 Yasser Studio.

3. **بيانات خريطة الشارع المفتوحة (OpenStreetMap):**
   - 323 إحداثية بلدية مشتقة من علاقات OpenStreetMap عبر GeoAlgeria، وهي متاحة بموجب [رخصة قاعدة البيانات المفتوحة (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/): **حقوق النشر © لمساهمي OpenStreetMap**.

4. **خرائط المتجهات والحدود الجغرافية (SVG و GeoJSON):**
   - حدود الولايات ومسارات الرسم المتجهة مشتقة من علاقات OpenStreetMap عبر مشروع [Algeria69WilayaMap](https://github.com/chemsallioua/Algeria69WilayaMap) المرخص برخصة **MIT**؛ حقوق النشر للحدود © لمساهمي OpenStreetMap بموجب رخصة ODbL 1.0.

لمزيد من التفاصيل، راجع ملفي [NOTICE](NOTICE) و [LICENSE](LICENSE).

---

## البناء من المصدر

```bash
# 1. التحقق الصارم من سلامة البيانات
python scripts/build.py --check --strict

# 2. بناء التوزيعات وحزم الكود والخرائط
python scripts/build.py

# 3. توليد ملفات Excel و CSV المكتبية
python scripts/export_excel.py

# 4. إعادة استيراد أحدث بيانات من المصدر
python scripts/import_source.py
python scripts/build.py
```

---

## المساهمة

المساهمات مرحب بها دائماً! يرجى مراجعة ملف [CONTRIBUTING.md](CONTRIBUTING.md) للتعرف على شروط توثيق البيانات من الجريدة الرسمية ومعايير الكود.

---

## الترخيص وحقوق المصادر

- **الكود والمكتبات البرمجية:** مرخص بموجب [رخصة MIT](LICENSE). حقوق النشر (c) 2026 test-bit-sys.
- **تجميع البيانات والرموز البريدية:** مستمدة من مشروع [GeoAlgeria](https://github.com/yasserstudio/geoalgeria) بموجب [رخصة MIT](https://opensource.org/licenses/MIT). حقوق النشر (c) 2025-2026 استوديو ياسر (https://yasser.studio).
- **إحداثيات OpenStreetMap المشتقة:** 323 إحداثية مركز بلدية مشتقة من علاقات OpenStreetMap عبر GeoAlgeria وتخضع لـ [رخصة قاعدة البيانات المفتوحة (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/) (**حقوق النشر © لمساهمي OpenStreetMap**)، وليست ضمن الملك العام (CC0).
- **التسميات والحدود الإدارية:** بيانات إدارية رسمية منقولة عن نصوص الجريدة الرسمية للجمهورية الجزائرية.

لمزيد من التفاصيل والبيانات القانونية الكاملة، يرجى مراجعة ملف [NOTICE](NOTICE).

</div>

---

<p align="right"><a href="#top">الرجوع لأعلى الصفحة ↑</a></p>
